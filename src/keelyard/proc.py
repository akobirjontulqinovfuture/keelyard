"""Running user commands portably."""

from __future__ import annotations

import os
import shlex
import signal
import subprocess
import sys
from pathlib import Path


def split_cmd(cmd: str) -> list[str] | str:
    """POSIX: shell-style split. Windows: pass the string to CreateProcess, which parses its own
    quoting (shlex would eat the backslashes in C:\\ paths)."""
    if os.name == "nt":
        return cmd
    return shlex.split(cmd)


def join_cmd(argv: list[str]) -> str:
    """Inverse of split_cmd for this platform."""
    if os.name == "nt":
        return subprocess.list2cmdline(argv)
    return shlex.join(argv)


def run_limited(cmd: str, cwd: Path, timeout: float) -> tuple[int, str]:
    """Run a command and, on timeout, stop everything it started: a test runner's children would otherwise keep the
    pipe open and the caller waiting. Raises subprocess.TimeoutExpired with the output so far."""
    group: dict = {} if sys.platform == "win32" else {"start_new_session": True}
    p = subprocess.Popen(split_cmd(cmd), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         encoding="utf-8", errors="replace", **group)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as e:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        p.communicate()
        raise e
    return p.returncode, out + err
