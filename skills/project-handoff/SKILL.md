---
name: project-handoff
description: Create or update a project handoff so a fresh agent session can continue with the relevant context, verified progress, and clear next steps when known. Use when the user requests a handoff or asks to preserve project work for continuation in another chat.
---

# Project Handoff

Write a handoff that helps a fresh agent understand the active work and
continue with a small amount of targeted reading.

Preserve the objective, consequential reasoning, current state, and
evidence that would otherwise be expensive to rediscover. Keep the
document understandable without the original conversation.

## Establish what is being handed over

Capture the project's relevant state, work from the current session,
important decisions, and unresolved items.

If the user specifies what the next session will do, tailor the handoff
to that task. Preserve whether the next session should discuss, review,
investigate, or implement.

If the next task is unspecified, provide orientation and preserve useful
context without inventing an assignment or asking the user to choose one.
State that the user will provide the next task.

Distinguish existing unfinished work and possible follow-ups from work
the next agent has been instructed to execute. Incorporate the user's
latest corrections and scope decisions.

## Gather reliable state

Read applicable project instructions and the existing handoff, if present.
Inspect the relevant plan, project context, and task artifacts as needed.

Use focused checks to confirm mutable facts such as the working directory,
branch, commit, uncommitted changes, and important external job status.
Do not reconstruct these facts solely from conversation memory.

Inspect enough relevant code or diffs to describe partial work accurately.
Avoid repeating broad project exploration when existing evidence and
targeted checks are sufficient.

Distinguish confirmed observations, user-reported information, hypotheses,
and unknowns. Do not turn an earlier assumption into an established fact.

Record verification that actually ran, its outcome, and the state it
applied to. Identify results invalidated by later changes. Do not rerun
checks solely to make the handoff appear freshly verified.

## Write the handoff

Save to `docs/HANDOFF.md` relative to the project root unless the user
specifies another location.

When updating an existing handoff, reconcile it with the current work.
Carry forward relevant unresolved items, replace stale statements, and
remove resolved details that no longer help continuation.

Do not overwrite an unrelated active handoff. Preserve its work and
resolve the destination when the intended replacement is unclear.

Organize the document around the information the next session needs.
Use the following sections where useful; omit empty sections and adapt
the structure to the task.

### Objective and scope

Explain the current task, intended result, and important constraints.
Reference the relevant plan or specification.

Preserve user decisions that would otherwise be lost, including explicit
scope boundaries and outstanding questions.

### Orientation and continuation

Provide a short reading list of essential files or document sections,
explaining what each contributes.

If the next task is known, identify its continuation point, first action,
prerequisites, and blockers.

Otherwise, explain where the previous session stopped and list relevant
unfinished work without directing the next agent to begin it. Avoid
requiring task-specific reading before the user supplies the task.

### Current state

Separate completed, partially completed, blocked, and unverified work.
For partial work, explain what exists and what remains.

Identify relevant changed files or components without reproducing an
exhaustive diff. Distinguish committed work from important local changes.
Do not attribute changes to an agent or user without evidence.

### Decisions and discoveries

Preserve consequential decisions and their reasons, especially reasoning
not already recorded in durable documentation.

Include findings, failed approaches, and gotchas when they change what
the next agent should do. Explain the evidence or conditions behind them.
Avoid a chronological account of every attempt.

Label unresolved hypotheses and state the check needed to resolve them.

### Verification and remaining gaps

Record relevant checks, actual outcomes, and important limitations.
Include exact commands, working directories, and prerequisites when
needed to reproduce a check.

Distinguish expected behavior from observed results. Make unfinished
verification visible even when implementation is complete.

Reference durable evidence where available. Include only short output
excerpts that help explain a result or failure.

### Workspace and external state

Record the snapshot date and relevant branch or commit when available.

When continuation depends on local changes, running services, external
jobs, environment setup, or pending human actions, explain their state
and how to inspect or resume them.

Record credential requirements or configuration locations without
including secret values. Do not assume a process or temporary artifact
will remain available in another session.

## Keep information in the appropriate document

Use the handoff for active work and session-specific knowledge.

Reference existing documentation instead of copying it:

- README for setup and usage.
- ARCHITECTURE, or the project's existing equivalent, for the implemented
  system and component relationships.
- PLAN for the intended approach, requirements, and tracked progress.
- Other specifications, decision records, issues, or evidence as relevant.

Use the files' actual paths and capitalization. Prefer repository-relative
paths and meaningful symbols or section names. Add line references when
they help locate a precise implementation detail.

Keep essential context in the handoff while linking to supporting detail.
Ensure important references are accessible to the intended next session.
If information exists only in the conversation or a disposable artifact,
preserve the necessary content or clearly identify the availability gap.

Writing a handoff does not require creating or restructuring other
documentation.

## Keep the document economical and cache friendly

Keep the handoff as short as it can be while supporting accurate
continuation. Around 400-1,000 words is a loose guide for substantial
handoffs, not a minimum or a hard limit.

Remove repetition, stale history, copied implementation, and inventories
that do not help orientation or the intended continuation. Preserve
essential constraints, reasoning, failures, and recovery information
even when more space is needed.

Preserve accurate wording, headings, and ordering when they remain
suitable. Make localized updates instead of regenerating unchanged
sections for stylistic reasons.

Keep stable project knowledge in its existing documentation and changing
session state in the handoff. Avoid unnecessary changes to referenced
documents.

Accuracy, clarity, and usefulness to the next agent take priority over
cache reuse. Rewrite or reorganize whenever that produces a better
handoff. Never retain stale or confusing content to preserve a cache.

Treat cache friendliness as a secondary optimization. Do not claim an
improved cache-hit rate without measurements from the relevant workflow.

## Check the handoff before presenting it

Perform one focused read-through from the perspective of a fresh agent:

- Is the active objective and authorized scope clear?
- Can the reader distinguish completed, partial, and unverified work?
- Are important decisions supported and uncertainties explicit?
- Do the essential references exist and lead to the relevant information?
- If a next task was specified, is its continuation point clear, with
  prerequisites and blockers visible?
- If the next task is unspecified, does the handoff preserve context
  without assigning work to the next agent?
- Have unresolved requests or important session-only findings been lost?
- Does any stale, duplicated, or sensitive content need removal?

Fix concrete gaps and contradictions, then inspect those corrections.

Present the saved path and briefly identify what the handoff covers,
including the continuation point when one was specified. Provide a short
starter prompt when useful, preserving the user's intended scope for the
next chat. When the next task is unspecified, the prompt should provide
orientation without instructing the next agent to begin unfinished work.

Creating the handoff does not authorize executing its next steps,
starting another chat, committing changes, or publishing information.
