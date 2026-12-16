#!/usr/bin/env python3
"""Request one self-review in the current Codex agent after workspace changes."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time


REVIEW_MARKER = "[Automatic self-review]"
EXCLUDED_DIRECTORIES = {
    ".git", ".codex", ".agents", ".aws", ".venv", "venv", "node_modules",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "bin", "obj", "target", "build", "dist", ".next", ".gradle", "Library",
}
MAX_FILES = 5000
MAX_HASH_BYTES = 64 * 1024 * 1024


def git(root, *arguments, check=True):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(root), *arguments],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8,
    )
    if check and result.returncode:
        raise RuntimeError("Git could not inspect the workspace")
    return result


def digest_bytes(content):
    return hashlib.sha256(content).hexdigest()


def file_digest(path):
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(metadata.st_mode):
        return "symlink:" + os.readlink(path)
    if not stat.S_ISREG(metadata.st_mode):
        return "special:" + str(metadata.st_mode)
    if metadata.st_size > 2 * 1024 * 1024:
        # Avoid reading large assets; record metadata without following symlinks.
        return f"large:{metadata.st_size}:{metadata.st_mtime_ns}:{metadata.st_ctime_ns}"
    return digest_bytes(path.read_bytes())


def names(result):
    return [os.fsdecode(name) for name in result.stdout.split(b"\0") if name]


def git_snapshot(root):
    head_result = git(root, "rev-parse", "--verify", "HEAD", check=False)
    head = head_result.stdout.decode().strip() if head_result.returncode == 0 else None
    if head:
        changed = names(git(root, "diff", "--name-only", "--no-renames", "-z", "HEAD", "--"))
    else:
        changed = names(git(root, "ls-files", "--cached", "-z"))
    untracked = names(git(root, "ls-files", "--others", "--exclude-standard", "-z"))
    paths = set(changed + untracked)
    if len(paths) > MAX_FILES:
        raise RuntimeError("Too many changed files for the automatic self-review hook")
    return {"kind": "git", "root": str(root), "head": head,
            "files": {name: file_digest(root / name) for name in sorted(paths)}}


def directory_snapshot(root):
    if root == Path(root.anchor) or root == Path.home():
        raise RuntimeError("Outside Git, open a project folder rather than your home or filesystem root")
    files = {}
    total_bytes = 0
    started = time.monotonic()
    def report_walk_error(error):
        raise error

    for directory, subdirectories, filenames in os.walk(root, followlinks=False, onerror=report_walk_error):
        subdirectories[:] = [name for name in subdirectories
                             if name not in EXCLUDED_DIRECTORIES
                             and not (Path(directory) / name).is_symlink()]
        for filename in filenames:
            path = Path(directory) / filename
            metadata = path.lstat()
            total_bytes += min(metadata.st_size, 2 * 1024 * 1024)
            if len(files) >= MAX_FILES or total_bytes > MAX_HASH_BYTES or time.monotonic() - started > 5:
                raise RuntimeError("Project exceeds the non-Git snapshot limit; use Git for reliable change detection")
            files[str(path.relative_to(root))] = file_digest(path)
    return {"kind": "directory", "root": str(root), "files": files}


def snapshot(cwd):
    root_result = git(cwd, "rev-parse", "--show-toplevel", check=False)
    if root_result.returncode == 0:
        return git_snapshot(Path(os.fsdecode(root_result.stdout).rstrip("\n")))
    return directory_snapshot(cwd)


def changed_paths(before, after):
    if (before["kind"], before["root"]) != (after["kind"], after["root"]):
        raise RuntimeError("Workspace changed during this turn; automatic review scope is unavailable")
    candidates = set(before["files"]) | set(after["files"])
    root = Path(before["root"])
    if before["kind"] == "git" and before["head"] != after["head"]:
        if before["head"] and after["head"]:
            candidates.update(names(git(root, "diff", "--name-only", "--no-renames", "-z",
                                        before["head"], after["head"], "--")))
        else:
            candidates.update(names(git(root, "ls-files", "--cached", "-z")))
    changed = []
    for name in sorted(candidates):
        if name in before["files"]:
            previous = before["files"][name]
        elif before["kind"] == "git" and before["head"]:
            original = git(root, "show", f'{before["head"]}:{name}', check=False)
            previous = digest_bytes(original.stdout) if original.returncode == 0 else None
        else:
            previous = None
        if previous != file_digest(root / name):
            changed.append(name)
    return changed


def review_prompt(paths, root):
    global_rules = Path(__file__).resolve().parents[2] / "AGENTS.md"
    listed_paths = json.dumps(paths[:100], ensure_ascii=True)
    remaining = f" ({len(paths) - 100} additional paths omitted)" if len(paths) > 100 else ""
    return (
        f"{REVIEW_MARKER}\n"
        "Continue in this same agent; do not spawn a reviewer or invoke /review. "
        "Perform one focused self-review of the changes you made for the current task before declaring completion. "
        "If you already completed that review, reuse its findings and inspect only task changes not covered by it. "
        f"Apply the global instructions at {global_rules}, applicable project AGENTS.md instructions, "
        "and relevant requirements of skills applicable to the original task. "
        "Reuse instructions already in context; read missing guidance only as needed. "
        "Do not activate unrelated skills or repeat entire workflows solely because this review was triggered. "
        "Check correctness, clarity, maintainability, and task-specific requirements for code, documentation, "
        "and other task artifacts using criteria appropriate to each. "
        "For code changes, use readable-code; when running checks, use testing-and-validation. "
        "For each issue, establish the specific change, applicable rule, concrete problem, and proportionate fix. "
        "Fix justified issues within the authorized task scope, preserve behavior, and inspect your fixes. "
        "Read callers or surrounding code only as needed. Avoid subjective nitpicks and unrelated refactoring. "
        "Rerun affected checks only when your fixes invalidate earlier results. "
        "Do not change tests or rules just to claim success. Report unresolved issues or verification gaps honestly. "
        "This is one review pass, not an instruction to iterate indefinitely. "
        "The following paths changed since the turn baseline; they may include concurrent user edits, "
        "so review and modify only your own task changes. "
        f"Workspace: {root}. Paths (JSON): {listed_paths}{remaining}"
    )


def handle_event(event, state):
    event_name = event["hook_event_name"]
    if event_name == "UserPromptSubmit":
        if str(event.get("prompt", "")).startswith(REVIEW_MARKER):
            return {}
        state.clear()
        state["review_requested"] = False
        try:
            state["baseline"] = snapshot(Path(event["cwd"]).resolve())
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            state["baseline_error"] = str(error)
            return {"systemMessage": f"Automatic self-review baseline unavailable: {error}"}
        return {}
    if event_name != "Stop":
        return {}
    if event.get("stop_hook_active") or state.get("review_requested"):
        return {}
    if not state.get("baseline"):
        detail = state.get("baseline_error", "Start a new turn after loading the hooks")
        return {"systemMessage": f"Automatic self-review was not triggered: no turn baseline is available. {detail}."}
    before = state["baseline"]
    after = snapshot(Path(event["cwd"]).resolve())
    paths = changed_paths(before, after)
    if not paths:
        return {}
    # Persist before returning a continuation, including across synthetic prompt events.
    state["review_requested"] = True
    return {"decision": "block", "reason": review_prompt(paths, before["root"])}


def main():
    try:
        event = json.load(sys.stdin)
        identity = json.dumps([event["session_id"], event["cwd"]])
        state_key = hashlib.sha256(identity.encode()).hexdigest()
        state_directory = Path(tempfile.gettempdir()) / f"codex-self-review-{os.getuid()}"
        state_directory.mkdir(mode=0o700, exist_ok=True)
        metadata = state_directory.lstat()
        if not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != os.getuid():
            raise RuntimeError("Self-review state directory is not owned by the current user")
        state_directory.chmod(0o700)
        state_file = state_directory / (state_key + ".json")
        descriptor = os.open(state_file, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "r+", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            content = stream.read()
            state = json.loads(content) if content else {}
            output = handle_event(event, state)
            stream.seek(0)
            json.dump(state, stream)
            stream.truncate()
        print(json.dumps(output))
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
        # A detection error is visible; it must never be described as a successful review.
        print(json.dumps({"systemMessage": f"Automatic self-review unavailable: {error}. "
                                           "Review completion has not been verified."}))


if __name__ == "__main__":
    main()
