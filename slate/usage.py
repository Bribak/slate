"""A local usage log, %APPDATA%/slate/usage.jsonl, for improving slate from how it is actually used.

Nothing leaves the machine and no file contents are written: calls and their timings, keys, errors with their stack traces,
window and monitor changes. "usage_log": false in state.json turns it off.

python -m slate.usage [days]   summarises the last 30 (or given) days
"""
import json
import os
import sys
import threading
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from statistics import median

from slate import state

MAX_BYTES = 2_000_000  # then usage.jsonl becomes usage.1.jsonl, so the log never holds more than about 4 MB
enabled = True
_lock = threading.Lock()


def log_file():
    return state.STATE_FILE.parent / 'usage.jsonl'  # looked up on each call, since the dev server and bench move STATE_FILE


def record(kind, **fields):
    if not enabled:
        return
    line = json.dumps({'t': datetime.now().isoformat(timespec = 'seconds'), 'pid': os.getpid(), 'kind': kind, **fields}, default = str)
    with _lock:
        try:
            path = log_file()
            path.parent.mkdir(parents = True, exist_ok = True)
            if path.is_file() and path.stat().st_size > MAX_BYTES:
                path.replace(path.with_name('usage.1.jsonl'))
            with path.open('a', encoding = 'utf-8') as f:
                f.write(line + '\n')
        except OSError:
            pass  # the log must never get in the way of the editor


def read(days = 30):
    since = (datetime.now() - timedelta(days = days)).isoformat()
    events = []
    for path in (log_file().with_name('usage.1.jsonl'), log_file()):
        try:
            lines = path.read_text(encoding = 'utf-8').splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                event = json.loads(line.lstrip('\0'))  # a hard reset leaves the log's unwritten tail as NUL bytes, which the next start's line follows
            except ValueError:
                continue  # a line cut short by a crash
            if event.get('t', '') >= since:
                events.append(event)
    return events


def summary(events):
    """Plain-text digest of the log: where time goes, what is used, what failed."""
    by_kind = defaultdict(list)
    for e in events:
        by_kind[e['kind']].append(e)
    sessions = defaultdict(list)  # pid: its events (pids are reused only long after)
    for e in events:
        sessions[e['pid']].append(e)
    ended = {e['pid'] for e in by_kind['end']}
    unended = [p for p in sessions if p not in ended and any(e['kind'] == 'start' for e in sessions[p])][:-1]  # the last may still run
    hours = (sum(e.get('seconds', 0) for e in by_kind['end'])
             + sum(_span(sessions[p]) for p in unended)) / 3600  # one that never closed counts up to its last line
    out = [f"{len(by_kind['start'])} sessions, {hours:.1f} h ({events[0]['t'][:10]} to {events[-1]['t'][:10]})" if events else 'no usage logged yet']
    if unended:
        out.append(f"{len(unended)} sessions ended without closing (killed, or the machine went down), last {sessions[unended[-1]][-1]['t'][:16]}")
    if by_kind['state_unreadable']:
        how = Counter(e.get('recovered') for e in by_kind['state_unreadable'])
        out.append(f"state.json unreadable at start {len(by_kind['state_unreadable'])} times: {how['backup']} restored from state.bak, {how['lost']} lost")
    if by_kind['ready']:
        out.append(f"startup to restored session: median {median(e['ms'] for e in by_kind['ready']):.0f} ms, max {max(e['ms'] for e in by_kind['ready']):.0f} ms")
        opened = [e['file_ms'] for e in by_kind['ready'] if e.get('file_ms')]
        if opened:
            out.append(f"startup to double-clicked file: median {median(opened):.0f} ms, max {max(opened):.0f} ms ({len(opened)} starts)")
    if by_kind['page']:
        started = [e['seconds'] for e in by_kind['page']]
        out.append(f"page asked for its state: median {median(started):.2f} s after launch, max {max(started):.2f} s"
                   f" ({len(started)} of {len(by_kind['shown'])} windows)")
    if by_kind['page_stalled']:
        out.append(f"page stalled {len(by_kind['page_stalled'])} times and was loaded again: {by_kind['page_stalled'][-1]}")
    if by_kind['renderer_failed']:  # win.reload_on_crash; the Crashpad dumps under webview/EBWebView say why (CLAUDE.md)
        why = Counter(e.get('reason', '?') for e in by_kind['renderer_failed'])
        out.append(f"page's renderer died {len(by_kind['renderer_failed'])} times ({', '.join(f'{r} {n}' for r, n in why.most_common())}),"
                   f" last {by_kind['renderer_failed'][-1]['t'][:16]}")
    if by_kind['port']:
        out.append(f"page server not on its usual port {len(by_kind['port'])} times (another listener held it)")
    out += _memory(sessions)
    calls, keys, long_tasks = defaultdict(lambda: [0, 0.0, 0.0, 0, 0]), Counter(), [0, 0, 0.0]
    for e in by_kind['activity']:
        for name, (n, total, worst, errors, *untimed) in e.get('calls', {}).items():
            c = calls[name]
            c[0] += n
            c[1] += total
            c[2] = max(c[2], worst)
            c[3] += errors
            c[4] += untimed[0] if untimed else 0  # made across a hidden page (since 2026-11-12): counted, not timed
        keys.update(e.get('keys', {}))
        n, slow, worst = e.get('long', [0, 0, 0])
        long_tasks = [long_tasks[0] + n, long_tasks[1] + slow, max(long_tasks[2], worst)]
    if calls:
        out.append('\nAPI calls (count, mean ms, max ms, errors):')
        out += [f'  {name:16} {n:7} {total / max(1, n - untimed):8.1f} {worst:8.0f} {errors:5}' for name, (n, total, worst, errors, untimed)
                in sorted(calls.items(), key = lambda kv: -kv[1][0])]
    if long_tasks[0]:
        out.append(f'\npage tasks over 50 ms: {long_tasks[0]}, over 200 ms: {long_tasks[1]}, longest {long_tasks[2]:.0f} ms')
    if by_kind['slow']:
        slow = Counter(e['call'] for e in by_kind['slow'])
        out.append('slow calls (over 1 s): ' + ', '.join(f"{name} x{n} (max {max(e['ms'] for e in by_kind['slow'] if e['call'] == name):.0f} ms)" for name, n in slow.most_common()))
    if keys:
        out.append('\nslate keys: ' + ', '.join(f'{k} {n}' for k, n in keys.most_common()))
    window = Counter(e['kind'] for e in events if e['kind'] in ('maximized', 'restored', 'monitor'))
    dpis = sorted({e['dpi'] for e in events if 'dpi' in e})
    if window or dpis:
        out.append('window: ' + ', '.join([f'{k} {n}' for k, n in window.items()] + [f"monitor DPIs seen {' '.join(map(str, dpis))}"]))
    errors = defaultdict(list)
    for e in by_kind['api_error'] + by_kind['js_error'] + by_kind['console_exit']:
        errors[(e['kind'], e.get('call', ''), e.get('message', str(e.get('code'))))].append(e)
    if errors:
        out.append('\nerrors (first seen per session; count, last seen):')
        for (kind, call, message), seen in sorted(errors.items(), key = lambda kv: -len(kv[1])):
            out.append(f"  {len(seen):4}  {seen[-1]['t'][:16]}  {kind} {call} {message}")
            frames = [line.strip() for line in seen[-1].get('stack', '').splitlines() if line.strip().startswith(('File ', 'at '))]
            if frames:  # the innermost frame: last in a Python traceback, first in a JS stack
                out.append('        ' + (frames[-1] if frames[-1].startswith('File ') else frames[0])[:200])
    return '\n'.join(out)


def _span(session):
    """Seconds from a session's first line to its last."""
    return (datetime.fromisoformat(session[-1]['t']) - datetime.fromisoformat(session[0]['t'])).total_seconds()


def _memory(sessions):
    """The page's heap per session, from the activity lines' `memory` ([heap MB, models, text, held, undo MB], app.js
    memoryNote): the longest sessions, with how the heap and what the models hold beyond their text grew. A page reloaded
    after its renderer died starts again from its own heap, so each run of the page counts on its own."""
    runs = []
    for pid, session in sessions.items():
        run = []
        for e in session:
            if e['kind'] in ('renderer_failed', 'start') and run:
                runs.append((pid, run))
                run = []
            if e['kind'] == 'activity' and e.get('memory'):
                run.append((e['t'], e['memory']))
        if run:
            runs.append((pid, run))
    lines = []
    for pid, run in sorted(runs, key = lambda r: -_span([{'t': r[1][0][0]}, {'t': r[1][-1][0]}]))[:3]:
        hours = _span([{'t': run[0][0]}, {'t': run[-1][0]}]) / 3600
        if hours < 1:
            continue
        first, last = run[0][1], run[-1][1]
        top = max(run, key = lambda m: m[1][0])
        lines.append(f"  {run[0][0][:16]}, {hours:.0f} h: heap {first[0]:.0f} -> {last[0]:.0f} MB (max {top[1][0]:.0f} at {top[0][5:16]}),"
                     f" {last[1]} models with {last[2]:.1f} M characters, {last[3]:.1f} M more held in buffers, undo {last[4]:.1f} MB")
    return ['\npage memory, longest runs (the renderer dies near a 256 MB heap):'] + lines if lines else []


if __name__ == '__main__':
    print(summary(read(days = int(sys.argv[1]) if len(sys.argv) > 1 else 30)))
