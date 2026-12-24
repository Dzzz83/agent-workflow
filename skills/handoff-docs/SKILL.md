---
name: handoff-docs
description: Prepare current work with scoped cleanup and affected documentation updates, then create or update a project handoff for continuation in a fresh chat. Use when the user requests a handoff or asks to preserve project work for another session; honor handoff-only requests.
---

# Handoff Docs

Help a fresh agent understand the current task and continue with minimal targeted
reading. Save to `docs/HANDOFF.md` relative to the project root unless the user
specifies another location.

## Output constraints

The handoff must not exceed **600 whitespace-separated words**, including
headings, tables, links and code blocks. Target **300–450 words**, not a minimum.
This also applies to an alternate handoff destination.

Keep only essential current-task context. Replace superseded state instead of
appending updates. Exclude session history, completed-work summaries, historical
experiments, verification inventories and copied documentation. Do not create
overflow documents or require reading historical records to bypass the cap.

Put diagnosis and failed approaches in the existing `DEBUG.md` or equivalent;
link its relevant section only when the current task needs it. Do not repeat the
explanation in the handoff. Preserve other durable facts in their authoritative
locations rather than copying them or moving unnecessary history elsewhere.

## Establish scope and state

Preserve the user's objective, latest corrections, authorized scope and whether
the next session should discuss, investigate, review or implement. Distinguish
possible follow-ups from assigned work. If the next task is unspecified, provide
orientation without inventing an assignment or asking the user to choose one;
state that the user will provide the next task.

Read applicable instructions and the existing handoff. Inspect only relevant
plan sections, project context, code, diffs and artifacts. Use focused checks for
mutable facts needed for continuation: branch, commit, local changes, external
jobs and evidence availability. Do not assume recorded PIDs mean processes are
running or local artifacts will exist on another machine.

Distinguish observed facts, user reports, hypotheses and unknowns. Reuse valid
verification results; do not rerun unchanged checks just to refresh the handoff.
Do not overwrite an unrelated active handoff; resolve its destination if unclear.

## Prepare the current work

A handoff request includes scoped cleanup and affected documentation updates.
For a **handoff-only** request, skip preparation changes and inspect only what is
needed to describe the state accurately.

Preserve essential session knowledge before cleanup. Limit cleanup to supported
leftovers from the current work and affected areas: disposable task-created
artifacts, unused code introduced by the work, stale references and redundant
explanations whose useful content is retained. Preserve unrelated changes and
material with uncertain purpose or ownership. Untracked does not mean disposable.

A handoff does not trigger whole-project cleanup. If the user explicitly requests
broader cleanup, use project-cleanup for that scope, respecting audit-only or
findings-first requests. Complete authorized cleanup before final documentation;
reuse preparation already completed rather than restarting it.

Update existing authoritative documents only where the work changed their facts,
commands, relationships or progress. Use architecture-docs for substantial
architecture updates. Do not create a documentation set or restart planning,
debugging or research workflows merely to record existing results.

If preparation is blocked, needs substantial investigation or risks exhausting
remaining context, preserve uncertain material and identify the deferred work.
Prioritize preserving the handoff over broad investigation. Refresh relevant
mutable state after preparation.

## Write essential continuation context

Use these sections only where useful; omit empty sections:

- **Task:** objective, intended result, authorized scope and critical constraints.
- **Current state:** where the task stands, relevant local changes, blockers and
  uncertainty. Include verification gaps or outcomes only if they affect the next
  action; link supporting evidence instead of listing checks or output.
- **Next action:** continuation point, prerequisites, essential files or precise
  document sections, and pending human input. Do not assign work when unspecified.
- **Preserve:** constraints, frozen artifacts, external jobs or environment details
  the next session must handle correctly. Include the branch, commit or snapshot
  date only when useful for continuation. Never include secret values.

Link README for setup, architecture documentation for system relationships, PLAN
for intended work and DEBUG for investigation. Use actual paths and capitalization,
prefer repository-relative links and specific sections, and verify accessibility.
If essential knowledge exists only in chat or disposable artifacts, preserve it
in the appropriate existing document before linking, or make the availability
gap explicit. Keep session-specific continuation state in the handoff.

## Check and deliver

Perform one focused read-through: is the task and scope clear, the next action
correct, uncertainty visible, essential constraints retained, and every included
fact necessary? Remove duplication, stale content and sensitive information;
fix broken references and inspect the corrections.

Run the project's handoff checker if available; otherwise count words with Python
`len(path.read_text(encoding="utf-8").split())`. Revise until at most 600 words.
Do not weaken the cap or checker. Length checks do not establish usefulness.

Report the saved path and continuation point briefly. Provide a short starter
prompt only when useful. Creating a handoff does not authorize executing its next
steps, starting another chat, committing changes or publishing information.
