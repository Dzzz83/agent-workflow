---
name: architecture-docs
description: Create or update a concise orientation map of the implemented project so readers can locate relevant code and understand component relationships. Use when writing or maintaining ARCHITECTURE.md or an equivalent existing project overview.
---

# Architecture Docs

Give a human or fresh agent the minimum context needed to navigate the current
project and understand how its main parts work together. Reduce unnecessary
rediscovery without turning the overview into a detailed system manual.

## Establish scope and destination

Determine whether the user requests initial documentation, a full refresh or a
focused update. Use project-root `docs/ARCHITECTURE.md` by default; respect a
requested path or existing equivalent. Maintain one authoritative orientation
map rather than creating overlapping architecture and project-context documents.
Do not remove an existing document or restructure unrelated documentation without
applicable authorization.

Describe the current implementation. Keep planned changes in PLAN, current task
continuation in HANDOFF, unresolved investigations in DEBUG, and measured results
in verification records or experiment reports. Follow actual project filenames
and conventions rather than creating these documents merely to populate links.

## Inspect only what establishes the map

Start with existing documentation and the relevant project structure. Verify
important ownership, entry points and interactions against source, configuration,
manifests, callers and tests. Trace representative flows where necessary; do not
read the entire repository or every implementation variant by default.

For a full overview, cover major subsystems beyond the latest task. For focused
updates, inspect the affected area and its relationships; broaden only when
concrete findings reveal wider drift. Reuse reliable findings while their basis
remains unchanged.

Distinguish source-supported structure from inferred intent, configured behavior,
test evidence and observed runtime success. Do not invent architectural rules,
claim absence from an incomplete search or imply that source inspection proves
a deployment works. Mention inspection limits only where they affect a necessary
claim; keep investigation backlogs elsewhere.

## Write essential orientation

Include a detail only if it materially helps readers locate relevant
implementation, understand component relationships, or avoid a consequential
mistake. Omit anything that serves none of these purposes.

Use only the sections needed for:

- **Purpose and boundaries:** what the project does and the major systems or
  external services it interacts with. Define unfamiliar terminology only when
  necessary to understand the map.
- **Components and entry points:** who owns each major responsibility or important
  state, and where execution or relevant work begins. Use a selective table or
  map with repository-relative paths and stable symbols, not a file inventory.
- **Main interactions:** essential data/control flows, ownership transitions and
  relationships. Include a small diagram only when it clarifies more than prose;
  do not repeat the same explanation in multiple forms.
- **Essential constraints:** boundaries, invariants or unusual behavior needed to
  change the system correctly. Summarize the rule and link deeper contracts.
- **Targeted references:** where to find task-specific protocols, operations,
  tests or other detail, with a brief indication of when it is needed.

Exclude detailed schemas, exhaustive parameters, algorithm walkthroughs, copied
code, full dependency lists, operating commands, experiment results, session
history and progress. Do not omit an essential constraint merely because its
supporting specification is detailed. Keep the minimum rule here and link its
authoritative explanation instead of copying it.

## Update without accumulating detail

Replace obsolete explanations instead of appending updates. Reconcile affected
paths, responsibilities, flows and references together. Preserve accurate sections
and useful organization rather than rewriting for style. Omit historical rationale
unless its current consequence is essential; link a relevant decision record.

Before removing unique technical detail, establish whether it remains necessary
and already has an authoritative home. Preserve required information within the
authorized scope, but do not automatically create extra files or move redundant
history into overflow documents. Avoid unnecessary timestamps and inventories.

There is no universal word cap or size checker. Length follows necessary project
structure, not session count. Correctness and human understanding take precedence
over cache reuse; do not claim performance or token savings without measurements.

## Review and deliver

Perform one focused read-through: can a reader understand the system boundaries,
locate the right components and follow their important interactions? Check claims
against inspected evidence, paths and links against their targets, and every
section against the necessity rule. Remove duplication, stale content and secrets.
Fix concrete gaps and inspect the corrections.

Use focused checks only when needed to establish a claim and authorized; prose
updates do not require a full runtime test. Report the saved path, scope and any
material uncertainty briefly. Documentation work alone does not authorize changing
implementation, introducing project rules or executing linked operational steps.
