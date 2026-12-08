"""Run script.py for the window. No tkinter here, so it can be tested without a display."""

import os
import signal
import subprocess
import sys
import threading
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "script.py"


def build_command(chosen, script=SCRIPT):
    """Return the command that runs the script on the chosen file.

    Raises ValueError, with a message for the user, if there is no such file.
    """
    if not chosen.strip():
        raise ValueError("Choose a file first.")
    path = Path(os.path.expanduser(chosen))  # never raises, unlike Path.expanduser
    if not path.is_file():
        # Windows "Copy as path" puts double quotes around the path. The text as typed
        # is tried first, so a file name that really contains quotes is left alone.
        text = chosen.strip()
        if len(text) >= 2 and text.startswith('"') and text.endswith('"'):
            path = Path(os.path.expanduser(text[1:-1]))
    if not path.is_file():
        raise ValueError(f"There is no file at {chosen}")
    # Absolute, because the script runs from its own folder. -u keeps normal output
    # and error messages in the order they were printed.
    return [sys.executable, "-u", str(script), str(path.absolute())]


class Job:
    """A command running in the background, so the window stays responsive."""

    def __init__(self, command, cwd=SCRIPT.parent):
        self.output = ""
        self.stopped = False
        self._process = subprocess.Popen(
            command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            # Mac and Linux: a process group of its own, so Stop can end all of it.
            start_new_session=True,
            # Windows: do not flash a console window.
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _read(self):
        self.output = self._process.communicate()[0]

    def done(self):
        return not self._reader.is_alive()

    def wait(self, timeout=None):
        self._reader.join(timeout)
        return self.done()

    def stop(self):
        """End the script and the programs it started."""
        # Not done also covers a script that has exited while a program it started
        # still holds the output open.
        if not self.done():
            self.stopped = True
            self._kill()

    def _kill(self):
        if os.name == "nt":
            if self._process.poll() is None:
                try:
                    subprocess.run(
                        ["taskkill", "/T", "/F", "/PID", str(self._process.pid)],
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW)
                except OSError:
                    pass  # taskkill could not be run; the script is still killed below
            self._process.kill()
        else:
            try:
                os.killpg(self._process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass  # the group has just ended

    def status(self):
        """One line describing how the finished job ended."""
        if self.stopped:
            return "Stopped."
        code = self._process.returncode
        return "Finished." if code == 0 else f"The script failed (exit code {code})."
