"""Enforce a 600-word handoff limit for the active project at Codex Stop."""
import json
from pathlib import Path
import subprocess
import sys


def result(event):
    cwd = Path(event.get("cwd") or Path.cwd())
    try:
        git = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=2)
        root = Path(git.stdout.strip()) if git.returncode == 0 else cwd
        path = root / "docs/HANDOFF.md"
        if not path.exists():
            return {}
        count = len(path.read_text(encoding="utf-8").split())
    except (OSError, UnicodeError, subprocess.TimeoutExpired) as error:
        return {"systemMessage": "Handoff check could not run: " + str(error)}
    if count <= 600:
        return {}
    message = f"{path} has {count} words; limit 600."
    if event.get("stop_hook_active"):
        return {"continue": False, "systemMessage": message + " Correction still required; automatic retries stopped."}
    return {"decision": "block", "reason": message + " Shorten to essential current-task context. Remove history and duplication, preserve critical constraints, and do not create overflow documents or weaken the limit."}


if __name__ == "__main__":
    print(json.dumps(result(json.load(sys.stdin))))
