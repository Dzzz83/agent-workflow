"""Install the self-review hook without changing unrelated hooks or trust settings."""

import json
from pathlib import Path
import shutil


def install():
    source = Path(__file__).resolve().parent
    codex_directory = Path.home() / ".codex"
    destination = codex_directory / "hooks" / "self-review"
    destination.mkdir(parents=True, exist_ok=True)
    for filename in ("hook.py", "test_hook.py", "README.md", "install.py"):
        if source / filename != destination / filename:
            shutil.copy2(source / filename, destination / filename)

    hooks_file = codex_directory / "hooks.json"
    original = hooks_file.read_text() if hooks_file.exists() else "{}"
    configuration = json.loads(original)
    hooks = configuration.setdefault("hooks", {})
    command = f'/usr/bin/python3 "{destination / "hook.py"}"'
    for event_name, status in (("UserPromptSubmit", "Recording self-review baseline"),
                               ("Stop", "Checking whether self-review is needed")):
        groups = hooks.setdefault(event_name, [])
        if not any(handler.get("command") == command
                   for group in groups for handler in group.get("hooks", [])):
            groups.append({"hooks": [{"type": "command", "command": command,
                                       "timeout": 30, "statusMessage": status}]})
    updated = json.dumps(configuration, indent=2) + "\n"
    if updated != original:
        backup = codex_directory / "hooks.json.before-self-review"
        if hooks_file.exists() and not backup.exists():
            shutil.copy2(hooks_file, backup)
        temporary = hooks_file.with_suffix(".json.self-review-install")
        temporary.write_text(updated)
        temporary.replace(hooks_file)

    instructions_file = codex_directory / "AGENTS.md"
    instructions = instructions_file.read_text()
    review_rule = (
        "- Before declaring a coding task complete, perform one focused self-review of\n"
        "  your task changes against the applicable global and project instructions.\n"
        "  Use the same agent unless a separate reviewer is explicitly requested. Fix\n"
        "  concrete readability, maintainability, and correctness problems within scope,\n"
        "  inspect the fixes, and rerun only checks invalidated by those fixes. Avoid\n"
        "  subjective rewrites and unrelated cleanup; report unresolved issues honestly.\n"
    )
    if review_rule not in instructions:
        anchor = "## Verification\n\n"
        if anchor not in instructions:
            raise RuntimeError("Global AGENTS.md has no Verification section; inspect before editing")
        backup = codex_directory / "AGENTS.md.before-self-review"
        if not backup.exists():
            shutil.copy2(instructions_file, backup)
        instructions_file.write_text(instructions.replace(anchor, anchor + review_rule, 1))

    print(f"Installed: {destination}")
    print("Preserved existing hooks. Added UserPromptSubmit and Stop handlers.")
    print("Added a focused self-review requirement under global Verification instructions.")
    print("Hook trust must be established through Codex's hooks interface; no trust settings were changed.")


if __name__ == "__main__":
    install()
