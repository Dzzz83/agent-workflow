# Automatic self-review

This user-level Codex hook requests one focused self-review in the current
agent after files change during a turn. It does not start another model or
subagent. The continuation uses normal Codex usage; change detection does not
call a model.

## Behavior

`UserPromptSubmit` records a baseline. `Stop` compares the current workspace with
that baseline and, if files changed, returns a continuation asking the same agent
to apply global and project instructions and relevant requirements of skills
applicable to the original task. It covers code, documentation, and other task
artifacts using criteria appropriate to each, including `readable-code` for code
changes and `testing-and-validation` when running checks. It asks the agent to fix
justified issues, inspect the fixes, and rerun only invalidated checks.

The prompt reuses instructions already in context and reads missing guidance only
as needed. It avoids unrelated skills, repeated workflows, unrelated refactoring,
and subjective nitpicks. If the task already received its focused self-review, the
agent reuses those findings and inspects only changes not covered by that review.
The global `AGENTS.md` also contains a concise self-review requirement in its
existing Verification section.

The loop guard requests at most one review continuation per real user turn. It
recognizes its own synthetic prompt and Codex's `stop_hook_active` flag. The
agent is instructed to inspect its fixes during that pass. The hook does not
independently verify review quality or enforce an additional review of every fix.

Git scope includes tracked, staged, untracked, deleted, and newly committed files.
Existing dirty files do not trigger review unless they change further. File paths
are candidates, not proof of authorship: simultaneous user edits may appear, and
the agent must preserve them. No source contents are saved in hook state.

Outside Git, the hook snapshots the current project directory, excluding common
dependency/build/cache folders. It does not follow symlinks into other folders.
Snapshots are bounded to 5,000 files, 64 MiB of small-file input, and approximately
five seconds; files over 2 MiB use metadata instead of content hashes. The Git
path limits dirty files to 5,000, but does not scan clean tracked source files.
Git-ignored files, excluded non-Git folders, secondary repositories outside the
working directory, and edits outside the current project are not monitored.
Use the standing self-review instruction for changes outside these boundaries.

If detection fails or a baseline is missing, the hook emits a visible warning.
It never claims a successful review. Discussion turns with no monitored file
changes do not request another model turn. Hooks can be disabled or fail, so this
is a workflow aid rather than proof of compliance.

State is stored as filenames and hashes in a private per-user directory under the
system temporary directory, keyed by session and working directory. A real prompt
replaces the previous state for that chat. OS temporary-directory cleanup removes
old session files; deleting that state is safe between turns.

## Activation and persistence

Installed files live under `~/.codex/hooks/self-review/`. Handlers are added to
`~/.codex/hooks.json`, preserving unrelated handlers. They apply to supported local
Codex sessions using this user configuration, across projects and future chats.
They do not automatically apply to remote hosts or cloud-orchestrated chats.

Review and trust both handlers through Codex's `/hooks` interface. Installing the
files does not bypass hook trust. Start a new chat or restart the desktop app to
reload hooks and instructions if an existing chat does not pick them up. The
terminal CLI and desktop app can use different Codex engines; inspect both if
you use both.

## Verification

Run from this directory:

```bash
/usr/bin/python3 -m unittest -b test_hook
```

Tests cover scope detection, existing dirty files, staged/untracked/deleted and
committed changes, non-Git behavior, failure reporting, and loop prevention.
Runtime discovery and trust should additionally be inspected with `hooks/list`
or the interactive `/hooks` interface. A real coding turn is needed to verify
the model performs the requested review; unit tests only verify the hook contract.

## Disable or remove

Disable the two self-review handlers in `/hooks`, or remove only handlers whose
command points to `hooks/self-review/hook.py` from `~/.codex/hooks.json`.
Preserve other hooks. Remove the self-review bullet from the Verification section
of `~/.codex/AGENTS.md` if you also want to remove the standing instruction.
Then reload Codex. The `self-review` directory can be removed after its handlers
are removed. Installation backups preserve the pre-install hooks and instructions;
restore them only if doing so will not overwrite later changes.
