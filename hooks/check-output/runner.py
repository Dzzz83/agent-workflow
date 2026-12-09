"""Run a supported check once, save its output, and print bounded diagnostics."""

import os
from pathlib import Path
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time

from adapters import command_kind, prepare, summarize as summarize_check
from pytest_adapter import summarize as summarize  # Retain the original public helper.

MAX_RUNS = 30
MAX_AGE = 7 * 86400


def log_directory():
    root = Path(tempfile.gettempdir()) / f"codex-pytest-output-{os.getuid()}"
    root.mkdir(mode=0o700, exist_ok=True)
    info = root.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) != 0o700
    ):
        raise OSError(
            f"Log directory must be owned by this user with mode 0700: {root}"
        )
    # Only delete completed runs created by this wrapper. Active runs are untouched.
    completed = sorted(
        (
            p
            for p in root.glob("run-*")
            if p.is_dir() and not p.is_symlink() and (p / "complete").is_file()
        ),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for index, folder in enumerate(completed):
        if index < MAX_RUNS - 1 and time.time() - folder.stat().st_mtime < MAX_AGE:
            continue
        # Do not recursively remove arbitrary files inserted in this directory.
        for name in ("output.log", "results.xml", "results.json", "complete"):
            (folder / name).unlink(missing_ok=True)
        try:
            folder.rmdir()
        except OSError:
            pass
    return Path(tempfile.mkdtemp(prefix="run-", dir=root))


def run(argv):
    tool = command_kind(argv)
    if tool is None:
        os.execvp(argv[0], argv)
    try:
        folder = log_directory()
    except OSError as error:
        print(
            f"Check filter unavailable: {error}. Running original command with unfiltered output.",
            flush=True,
        )
        os.execvp(argv[0], argv)
    log = folder / "output.log"
    command, report = prepare(tool, argv, folder)
    started = time.monotonic()
    child = None
    received = None

    def forward(signum, frame):
        nonlocal received
        received = signum
        if child is not None:
            try:
                os.killpg(child.pid, signum)
            except ProcessLookupError:
                pass

    previous = {
        sig: signal.signal(sig, forward)
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    }
    try:
        with log.open("wb") as output:
            try:
                child = subprocess.Popen(
                    command,
                    stdout=output,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
                if received is not None:
                    forward(received, None)
                code = child.wait()
            except OSError as error:
                output.write(f"Unable to start check: {error}\n".encode())
                code = 127
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    print("Command: " + shlex.join(argv))
    if received is not None:
        print(f"Run interrupted by signal {received}; results may be incomplete.")
    print(summarize_check(tool, report, log, code, time.monotonic() - started))
    print(f"Full log: {log}", flush=True)
    if report is not None:
        print(f"Structured results: {report}", flush=True)
    (folder / "complete").touch()
    if code < 0:
        # Preserve actual signal termination, not just a success-like exit code.
        signal.signal(-code, signal.SIG_DFL)
        os.kill(os.getpid(), -code)
    return code


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments[:1] == ["--"]:
        arguments = arguments[1:]
    if not arguments:
        sys.exit("Usage: runner.py -- <supported check command> [arguments]")
    sys.exit(run(arguments))
