"""Rewrite supported direct checks; never execute them inside the hook."""

import json
from pathlib import Path
import re
import shlex
import sys
from adapters import command_kind


def distrobox_command(argv):
    """Split an explicit container invocation without interpreting shell code."""
    if not argv:
        return None
    name = Path(argv[0]).name
    if name == "distrobox" and argv[1:2] == ["enter"]:
        index = 2
    elif name == "distrobox-enter":
        index = 1
    else:
        return None
    named = False
    while index < len(argv):
        arg = argv[index]
        if arg in {"--", "-e", "--exec"}:
            inner = argv[index + 1:]
            if named and command_kind(inner) is not None:
                return argv[:index + 1], inner
            return None
        if arg in {"--name", "-n"}:
            if (
                named
                or index + 1 >= len(argv)
                or not argv[index + 1]
                or argv[index + 1].startswith("-")
            ):
                return None
            named = True
            index += 2
        elif arg in {"--no-tty", "-T", "--clean-path", "--no-workdir", "-nw"}:
            index += 1
        elif not named and arg and not arg.startswith("-"):
            named = True
            index += 1
        else:
            return None
    return None


def check_command(command):
    # Conservative by design: shell evaluation must remain the shell's job.
    if not isinstance(command, str) or re.search(r"[\n\r$`;&|<>(){}*?\[\]~#]", command):
        return None
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    if not argv:
        return None
    return argv if command_kind(argv) is not None or distrobox_command(argv) else None


def pytest_command(command):
    """Retain the original classifier API for regression checks."""
    argv = check_command(command)
    return argv if argv and command_kind(argv) == "pytest" else None


def handle(event):
    if event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") not in {
        "Bash",
        "exec_command",
        "shell_command",
        "shell",
    }:
        return {}
    inputs = event.get("tool_input", {})
    # Actual Codex Bash hook input uses command, even for exec_command calls.
    key = "command" if "command" in inputs else "cmd"
    argv = check_command(inputs.get(key))
    if argv is None:
        return {}
    runner = Path(__file__).resolve().with_name("runner.py")
    container = distrobox_command(argv)
    prefix, inner = container if container else ([], argv)
    rewritten = shlex.join([*prefix, "/usr/bin/python3", str(runner), "--", *inner])
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "updatedInput": {**inputs, key: rewritten},
        }
    }


if __name__ == "__main__":
    try:
        result = handle(json.load(sys.stdin))
    except (ValueError, TypeError, AttributeError):
        result = {}  # An unexpected event must leave the original command intact.
    print(json.dumps(result))
