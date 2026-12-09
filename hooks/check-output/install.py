"""Install the tested scripts and add one global hook without replacing others."""

import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import sys


def install(home):
    source = Path(__file__).resolve().parent
    scripts = sorted(
        path.name
        for path in source.glob("*.py")
        if path.name not in {"install.py", "runtime_status.py"}
    )
    digest = hashlib.sha256(
        b"".join(name.encode() + (source / name).read_bytes() for name in scripts)
    ).hexdigest()[:16]
    destination = home / "hooks" / f"pytest-output-filter-{digest}"
    home.mkdir(parents=True, exist_ok=True)
    config = home / "hooks.json"
    original = config.read_bytes() if config.exists() else None
    document = json.loads(original) if original is not None else {}
    groups = document.setdefault("hooks", {}).setdefault("PreToolUse", [])
    command = shlex.join(["/usr/bin/python3", str(destination / "hook.py")])
    handler = {
        "matcher": "^Bash$",
        "hooks": [
            {
                "type": "command",
                "command": command,
                "timeout": 5,
                "statusMessage": "Preparing concise check output",
            }
        ],
    }
    if handler in groups:
        return destination
    # Replace only our own exact handler shape; never remove unrelated hooks.
    owned_indexes = []
    for index, group in enumerate(groups):
        items = group.get("hooks", [])
        if group.get("matcher") == "^Bash$" and len(items) == 1:
            item = items[0]
            try:
                old_command = shlex.split(item.get("command", ""))
            except ValueError:
                continue
            if len(old_command) == 2 and old_command[0] == "/usr/bin/python3":
                old_path = Path(old_command[1])
                if (
                    old_path.parent.parent == home / "hooks"
                    and old_path.parent.name.startswith("pytest-output-filter-")
                    and old_path.name == "hook.py"
                ):
                    owned_indexes.append(index)
    if len(owned_indexes) > 1:
        raise RuntimeError(
            "Multiple output filter hooks found; resolve duplicates before installing."
        )
    destination.mkdir(parents=True, exist_ok=True)
    for name in [*scripts, "README.md"]:
        shutil.copyfile(source / name, destination / name)
    if owned_indexes:
        groups[owned_indexes[0]] = handler
    else:
        groups.append(handler)
    if original is not None:
        backup = home / f"hooks.json.before-pytest-filter-{digest}"
        if not backup.exists():
            backup.write_bytes(original)
    temporary = home / f".hooks-pytest-{os.getpid()}.json"
    try:
        temporary.write_text(json.dumps(document, indent=2) + "\n")
        os.replace(temporary, config)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


if __name__ == "__main__":
    print(install(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".codex"))
