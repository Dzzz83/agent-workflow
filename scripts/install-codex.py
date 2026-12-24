#!/usr/bin/env python3
"""Install this bundle into local Codex directories without replacing other hooks."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def digest(content):
    return hashlib.sha256(content).hexdigest() if content is not None else None


def read_file(path):
    if path.is_symlink():
        raise RuntimeError(f"Refusing to replace symlink: {path}")
    return path.read_bytes() if path.exists() else None


def encode(content):
    return base64.b64encode(content).decode() if content is not None else None


def decode(content):
    return base64.b64decode(content) if content is not None else None


def atomic_write(path, content):
    if content is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".agent-workflow-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def json_bytes(value):
    return (json.dumps(value, indent=2) + "\n").encode()


def desired_files(codex_home, skills_home):
    files = {codex_home / "AGENTS.md": (ROOT / "instructions/AGENTS.md").read_bytes()}
    for path in sorted((ROOT / "skills").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files[skills_home / path.relative_to(ROOT / "skills")] = path.read_bytes()
    for name in ("hook.py", "install.py", "test_hook.py", "README.md"):
        files[codex_home / "hooks/self-review" / name] = (ROOT / "hooks/self-review" / name).read_bytes()
    source = ROOT / "hooks/check-output"
    scripts = sorted(path for path in source.glob("*.py")
                     if path.name not in {"install.py", "runtime_status.py"})
    fingerprint = hashlib.sha256(b"".join(path.name.encode() + path.read_bytes()
                                        for path in scripts)).hexdigest()[:16]
    filter_home = codex_home / "hooks" / f"pytest-output-filter-{fingerprint}"
    for path in [*scripts, source / "README.md"]:
        files[filter_home / path.name] = path.read_bytes()
    files[codex_home / "hooks/handoff-limit/hook.py"] = (ROOT / "hooks/handoff-limit/hook.py").read_bytes()
    return files, filter_home


def hook_groups(codex_home, filter_home):
    def handler(script, timeout, status):
        return {"type": "command", "command": shlex.join(["/usr/bin/python3", str(script)]),
                "timeout": timeout, "statusMessage": status}

    return {
        "PreToolUse": {"matcher": "^Bash$", "hooks": [handler(filter_home / "hook.py", 5,
                                                             "Preparing concise check output")]},
        # Retain ownership records so updates disable the old mechanical review
        # and uninstall can still restore registrations that predated the bundle.
        "UserPromptSubmit": None,
        "Stop": {"hooks": [handler(codex_home / "hooks/handoff-limit/hook.py", 5,
                                    "Checking the handoff word limit")]},
    }


def is_owned_command(event, handler, codex_home):
    if handler.get("type") != "command":
        return False
    try:
        command = shlex.split(handler.get("command", ""))
    except ValueError:
        return False
    if len(command) != 2 or command[0] != "/usr/bin/python3":
        return False
    script = Path(command[1])
    if event == "PreToolUse":
        return (script.name == "hook.py" and script.parent.parent == codex_home / "hooks"
                and re.fullmatch(r"pytest-output-filter-[0-9a-f]{16}", script.parent.name) is not None)
    return ((event in {"UserPromptSubmit", "Stop"} and script == codex_home / "hooks/self-review/hook.py")
            or (event == "Stop" and script == codex_home / "hooks/handoff-limit/hook.py"))


def is_owned_group(event, group, codex_home):
    handlers = group.get("hooks", [])
    if not any(is_owned_command(event, handler, codex_home) for handler in handlers):
        return False
    expected_matcher = "^Bash$" if event == "PreToolUse" else None
    if len(handlers) != 1 or (group.get("matcher") or None) != expected_matcher:
        raise RuntimeError(f"Owned {event} hook has a custom group shape; reconcile it first")
    return True


def merge_hooks(document, desired, state, codex_home, uninstall=False):
    # Parse a private copy so planning/dry-run never mutates the caller's data.
    result = json.loads(json.dumps(document))
    if not isinstance(result, dict) or not isinstance(result.get("hooks", {}), dict):
        raise RuntimeError("hooks.json must contain an object with a hooks object")
    hooks = result.setdefault("hooks", {})
    for event, group in desired.items():
        groups = hooks.setdefault(event, [])
        if not isinstance(groups, list):
            raise RuntimeError(f"Invalid {event} hook groups; no files were installed")
        for item in groups:
            if not isinstance(item, dict):
                raise RuntimeError(f"Invalid {event} hook group; expected an object")
            handlers = item.get("hooks", [])
            if not isinstance(handlers, list) or any(not isinstance(handler, dict) for handler in handlers):
                raise RuntimeError(f"Invalid {event} hook handlers; expected a list of objects")
        indexes = [i for i, current in enumerate(groups) if is_owned_group(event, current, codex_home)]
        if len(indexes) > 1:
            raise RuntimeError(f"Multiple owned {event} hooks; resolve them before installation")
        previous = state.get("hooks", {}).get(event)
        if previous and previous["installed"] is not None and not indexes:
            raise RuntimeError(f"Managed {event} hook is missing or its command changed; reconcile it first")
        if indexes:
            current = groups[indexes[0]]
            if previous and current != previous["installed"]:
                raise RuntimeError(f"Managed {event} hook was edited; preserve or reconcile it first")
            before = previous["before"] if previous else current
            target = before if uninstall else group
            if target is None:
                del groups[indexes[0]]
            else:
                groups[indexes[0]] = target
        else:
            before = previous["before"] if previous else None
            target = before if uninstall else group
            if target is not None:
                groups.append(target)
        if not uninstall:
            state.setdefault("next_hooks", {})[event] = {"before": before, "installed": group}
    return result


def check_parent_paths(path, roots):
    root = next((root for root in roots if path.is_relative_to(root)), None)
    if root is None:
        raise RuntimeError(f"Managed path is outside the selected destinations: {path}")
    for parent in path.parents:
        if parent == root:
            break
        if parent.is_symlink():
            raise RuntimeError(f"Managed directory is a symlink: {parent}")


def transact(changes, state_path, new_state):
    before = {path: read_file(path) for path in changes}
    before[state_path] = read_file(state_path)
    state_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    state_path.parent.chmod(0o700)
    backup = state_path.parent / "backups" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    atomic_write(backup, json_bytes({str(path): encode(content) for path, content in before.items()}))
    print(f"Local recovery backup: {backup}")
    applied = []
    try:
        for path, content in {**changes, state_path: json_bytes(new_state) if new_state else None}.items():
            atomic_write(path, content)
            applied.append(path)
    except OSError:
        for path in reversed(applied):
            atomic_write(path, before[path])
        raise


def run(action, codex_home, skills_home, dry_run=False, replace=False):
    if not sys.platform.startswith("linux") or not Path("/usr/bin/python3").is_file():
        raise RuntimeError("This installer supports Linux with /usr/bin/python3; see docs/PORTING.md")
    if codex_home == skills_home or codex_home.is_relative_to(skills_home):
        raise RuntimeError("The skill destination must not contain the Codex configuration directory")
    state_path = codex_home / "agent-workflow/install-state.json"
    check_parent_paths(state_path, (codex_home,))
    raw_state = read_file(state_path)
    state = json.loads(raw_state) if raw_state else {}
    if state and (state.get("version") != 1 or state.get("skills_home") != str(skills_home)):
        raise RuntimeError("Installation state or skill destination differs; use the original destinations")
    files, filter_home = desired_files(codex_home, skills_home)
    groups = hook_groups(codex_home, filter_home)
    hooks_path = codex_home / "hooks.json"
    raw_hooks = read_file(hooks_path)
    document = json.loads(raw_hooks) if raw_hooks else {}
    roots = (codex_home, skills_home)
    for filename in set(map(str, files)) | set(state.get("files", {})):
        check_parent_paths(Path(filename), roots)
    check_parent_paths(hooks_path, roots)
    if action == "status":
        if not state:
            print("No bundle installation is recorded.")
            return 1
        drift = False
        for filename, record in state["files"].items():
            path = Path(filename)
            actual = read_file(path)
            expected = files.get(path)
            installed_ok = digest(actual) == record["sha256"]
            source_ok = expected is not None and digest(expected) == record["sha256"]
            if not installed_ok:
                label = "local drift"
            elif not source_ok:
                label = "source update available"
            else:
                label = "unchanged"
            if label != "unchanged":
                print(f"{label}: {path}")
                drift = True
        for event, record in state["hooks"].items():
            current_groups = document.get("hooks", {}).get(event, [])
            if record["installed"] is None:
                if any(is_owned_group(event, group, codex_home) for group in current_groups):
                    print(f"Hook registration drift: {event}")
                    drift = True
            elif (record["installed"] not in current_groups
                  or sum(is_owned_group(event, group, codex_home) for group in current_groups) != 1):
                print(f"Hook registration drift: {event}")
                drift = True
            elif record["installed"] != groups[event]:
                print(f"Hook source update available: {event}")
                drift = True
        for path in files:
            if str(path) not in state["files"]:
                print(f"New source file: {path}")
                drift = True
        print("Installation matches the checkout." if not drift else "Reconcile the reported differences before updating.")
        return int(drift)
    if action == "uninstall" and not state:
        raise RuntimeError("No bundle installation is recorded; no files were removed")
    if action == "install":
        # Keep an already working legacy location, but refuse duplicate discoveries.
        candidates = {codex_home / "skills", Path.home() / ".agents/skills"} - {skills_home}
        if codex_home == Path.home() / ".codex":
            for alternate in candidates:
                for skill in (ROOT / "skills").iterdir():
                    if (alternate / skill.name / "SKILL.md").exists():
                        raise RuntimeError(f"Duplicate skill would be discoverable: {alternate / skill.name}; choose or reconcile one location")
    changes = {}
    next_files = {}
    desired = {} if action == "uninstall" else files
    for filename in sorted(set(map(str, desired)) | set(state.get("files", {}))):
        path = Path(filename)
        current = read_file(path)
        previous = state.get("files", {}).get(filename)
        expected = desired.get(path)
        if previous:
            if current is not None and digest(current) != previous["sha256"] and not (replace and action == "install"):
                raise RuntimeError(f"Managed file was edited: {path}; reconcile it or use --replace for installation")
            original = decode(previous["before"])
        else:
            original = current
            if current is not None and current != expected and not replace:
                raise RuntimeError(f"Existing file differs: {path}; merge it first or explicitly use --replace")
        target = expected if expected is not None else original
        if current != target:
            changes[path] = target
        if expected is not None:
            next_files[filename] = {"sha256": digest(expected), "before": encode(original)}
    merged = merge_hooks(document, groups, state, codex_home, uninstall=action == "uninstall")
    if merged != document:
        changes[hooks_path] = json_bytes(merged)
    next_state = ({"version": 1, "skills_home": str(skills_home), "files": next_files,
                   "hooks": state.pop("next_hooks")} if action == "install" else None)
    if action == "install" and state == next_state and not changes:
        print("Already installed; no changes.")
        return 0
    print(f"{action}: Codex home {codex_home}; skills {skills_home}")
    for path, content in changes.items():
        print(f"  {'write' if content is not None else 'remove'} {path}")
    if dry_run:
        print("Dry run: no files or settings changed.")
        return 0
    transact(changes, state_path, next_state)
    print("Done. Review/trust hooks locally and restart if discovery needs reloading.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "status", "uninstall"))
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--skills-home", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--replace", action="store_true", help="Explicitly replace conflicting instruction/skill files, with local backup")
    args = parser.parse_args()
    default_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    codex_home = (args.codex_home or default_home).expanduser().resolve()
    if (args.codex_home is not None or default_home != Path.home() / ".codex") and args.skills_home is None:
        parser.error("Custom Codex homes require --skills-home to avoid writing skills into the real user profile")
    legacy = codex_home / "skills"
    has_legacy = any((legacy / skill.name / "SKILL.md").exists() for skill in (ROOT / "skills").iterdir())
    skills_home = (args.skills_home or (legacy if has_legacy else Path.home() / ".agents/skills")).expanduser().resolve()
    try:
        return run(args.action, codex_home, skills_home, args.dry_run, args.replace)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        print(f"Setup stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
