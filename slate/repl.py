"""The persistent Python console: one child interpreter whose variables survive between runs, until restarted."""
import codecs
import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

from slate import usage
from slate.system import NO_WINDOW, console_python

CHILD = Path(__file__).with_name('repl_child.py')
FLUSH_EVERY = 0.05
PAPER = '#2B2B2B'  # style.css's --bg, the console's background, which viscose's dark palettes draw their page in
MAX_CHUNK = 200_000


class Console:
    def __init__(self, emit, palette = None):
        self._emit = emit  # emit(list of [kind, payload]); called from a background thread, at most every FLUSH_EVERY seconds
        self._palette = palette  # viscose's default in the console, from the settings
        self._proc, self._port, self._child = None, None, None
        self.python = None  # the python.exe running now
        self._pending, self._lock = [], threading.Lock()
        self._waiting = threading.Event()  # set by _push: the flusher sleeps until there is output, not every FLUSH_EVERY
        self._next_id = 0
        threading.Thread(target = self._flusher, daemon = True).start()

    def _push(self, kind, payload):
        with self._lock:
            if self._pending and self._pending[-1][0] == kind and kind in ('o', 'e'):
                self._pending[-1][1] += payload
            else:
                self._pending.append([kind, payload])
            self._waiting.set()

    def _flusher(self):
        while True:
            self._waiting.wait()  # polling every FLUSH_EVERY woke slate 20 times a second for the whole session, console or not
            time.sleep(FLUSH_EVERY)  # what follows within that time goes in the same batch
            with self._lock:
                self._waiting.clear()
                batch, self._pending = self._pending, []
            for item in batch:
                if item[0] in ('o', 'e') and len(item[1]) > MAX_CHUNK:  # a runaway print loop must not freeze the window
                    item[1] = f'... ({len(item[1]) - MAX_CHUNK} characters skipped)\n' + item[1][-MAX_CHUNK:]
            if batch:
                self._emit(batch)

    @staticmethod
    def executable(python = None):
        """The python.exe that runs for a console Python setting. repl_child.py is stdlib-only, so any Python 3.8+ (a venv, a
        conda env) can run it; without one, or when it is gone, the Python slate runs on."""
        return console_python(python if python and Path(python).is_file() else sys.executable)  # the child needs real stdio pipes

    def start(self, cwd = None, paths = (), python = None):
        self.stop()
        env = dict(os.environ, PYTHONIOENCODING = 'utf-8', PYTHONUNBUFFERED = '1')
        env.setdefault('MPLBACKEND', 'module://slate_inline')  # figures in the console (repl_child.py); a backend set by hand wins
        env.setdefault('GLYCOWORK_RICH_DISPLAY', '1')  # GlycoDraw then returns its drawing, which shows itself, rather than a matplotlib figure
        env.setdefault('GLYCOWORK_DARK_DISPLAY', '1')  # and its drawings display, and inline with as_markdown(), as die-cut stickers (glycowork 1.11.1+)
        env.setdefault('SLATE_FIGURE_PAPER', PAPER)  # viscose figures in their dark versions, on the console's own background
        if self._palette:
            env['SLATE_FIGURE_PALETTE'] = self._palette
        if python and not Path(python).is_file():
            self._push('e', f'{python} not found; using the Python slate runs on\n')
        python = self.executable(python)
        self.python = str(python)
        self._proc = subprocess.Popen([str(python), '-u', str(CHILD), *paths], stdin = subprocess.PIPE, stdout = subprocess.PIPE,
                                      stderr = subprocess.PIPE, cwd = cwd if cwd and os.path.isdir(cwd) else None, env = env,
                                      creationflags = NO_WINDOW)
        proc = self._proc
        threading.Thread(target = self._read_out, args = (proc,), daemon = True).start()
        threading.Thread(target = self._read_err, args = (proc,), daemon = True).start()

    def _read_out(self, proc):
        for raw in proc.stdout:
            line = raw.decode('utf-8', errors = 'replace')
            try:
                msg = json.loads(line)
            except ValueError:
                msg = None
            if not isinstance(msg, dict):
                self._push('o', line)  # written straight to the file descriptor, e.g. by a subprocess
            elif 'o' in msg or 'e' in msg:
                key = 'o' if 'o' in msg else 'e'
                self._push(key, msg[key])
            elif 'port' in msg:
                if proc is self._proc:
                    self._port, self._child = msg['port'], msg.get('pid')  # its own word: a venv's python.exe on Windows is a launcher, whose process only starts the interpreter
            else:
                for key, value in msg.items():
                    self._push(key, value)
        code = proc.wait()
        if proc is self._proc:  # not stopped by slate: the code exited, or the interpreter crashed
            self._proc = None
            self._push('stopped', code)
            if code:  # 0 is exit() or the end of input
                usage.record('console_exit', code = code)

    def _read_err(self, proc):
        decoder = codecs.getincrementaldecoder('utf-8')(errors = 'replace')
        while chunk := proc.stderr.read1(65536):
            self._push('e', decoder.decode(chunk))

    def run(self, code, cwd = None, paths = (), python = None, source = None):
        """source: {file, line, text, whole} for code from a file in the editor. Its project's Python runs it: a console running
        another Python restarts first, since the code imports that project's packages."""
        if self._proc is not None and source and os.path.normcase(str(self.executable(python))) != os.path.normcase(self.python):
            self._push('sys', f'Restarting with {self.executable(python)}, the Python set for this project; variables are reset')
            self.start(cwd, paths, python)
        elif self._proc is None:
            self.start(cwd, paths, python)
        self._next_id += 1
        self._send({'code': code, 'id': self._next_id, **(source or {})})
        return self._next_id

    def set_palette(self, palette):
        self._palette = palette
        if self._proc is not None:
            self._send({'palette': palette})

    def save_figure(self, figure, kind, path):
        """False when the console that showed the figure is gone."""
        if self._proc is None or not figure.startswith(f'{self._child}-'):
            return False
        self._send({'save': figure, 'kind': kind, 'path': path})
        return True

    def redraw_figure(self, figure, palette):
        """False when the console that showed the figure is gone."""
        if self._proc is None or not figure.startswith(f'{self._child}-'):
            return False
        self._send({'redraw': figure, 'palette': palette})
        return True

    def interrupt(self):
        if self._proc is None or self._port is None:
            return
        try:
            with socket.create_connection(('127.0.0.1', self._port), timeout = 2) as conn:
                conn.sendall(b'i')
        except OSError:
            pass

    def _send(self, msg):
        try:
            self._proc.stdin.write((json.dumps(msg) + '\n').encode('ascii'))
            self._proc.stdin.flush()
        except (OSError, AttributeError):
            self._push('stopped', None)

    def stop(self):
        proc, self._proc, self._port, self.python = self._proc, None, None, None
        if proc is not None and proc.poll() is None:
            proc.kill()
