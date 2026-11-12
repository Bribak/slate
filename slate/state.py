"""Session state (open folders, tabs, layout, console history) in state.json: %APPDATA%\\slate, or ~/Library/Application Support/slate."""
import json
import threading
import time

from slate import workspace
from slate.system import data_dir

STATE_FILE = data_dir() / 'state.json'
BACKUP_EVERY = 600  # seconds between refreshes of state.bak while slate runs
_lock = threading.Lock()  # the page's saves and the window's closing save arrive on different threads, and share one .tmp file
recovered = None  # what load() had to do instead of reading state.json: 'backup' or 'lost', for the usage log


def _beside(suffix):
    return STATE_FILE.with_name(STATE_FILE.stem + suffix)  # looked up on each call, since the dev server and the tools move STATE_FILE


def load():
    """The saved session. Each start that reads it keeps a copy as state.bak (refreshed by save every BACKUP_EVERY), which a
    state.json a hard reset turned into NUL bytes falls back to (2026-11-12: Daniel's 50 tabs, six folders and settings were lost that way); the unreadable
    file is moved aside as state.bad.json, not overwritten by the first save."""
    global recovered
    try:
        data = STATE_FILE.read_bytes()
    except OSError:
        return {}  # a first start
    try:
        state = json.loads(data.decode('utf-8'))
        if not isinstance(state, dict):
            raise ValueError('not a session')
    except ValueError:
        try:
            STATE_FILE.replace(_beside('.bad.json'))
            state = json.loads(_beside('.bak').read_text(encoding = 'utf-8'))
            recovered = 'backup'
        except (OSError, ValueError):
            recovered = 'lost'
            return {}
    try:
        workspace.write_durably(_beside('.bak'), json.dumps(state, indent = 1).encode('utf-8'))
    except OSError:
        pass
    return state


def save(state):
    with _lock:
        STATE_FILE.parent.mkdir(parents = True, exist_ok = True)
        tmp = STATE_FILE.with_suffix('.tmp')
        data = json.dumps(state, indent = 1).encode('utf-8')
        workspace.write_durably(tmp, data)
        tmp.replace(STATE_FILE)  # write, flush, then rename, so neither a crash mid-save nor a hard reset after it loses the session
        backup = _beside('.bak')
        try:
            age = time.time() - backup.stat().st_mtime
        except OSError:
            age = BACKUP_EVERY + 1  # none yet: a first start
        if age > BACKUP_EVERY:  # sessions run for days, so the copy from the start goes stale
            try:
                workspace.write_durably(backup, data)
            except OSError:
                pass
