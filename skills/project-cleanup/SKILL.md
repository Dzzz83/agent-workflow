---
name: project-cleanup
description: Identify and remove unnecessary, redundant, or obsolete code, configuration, documentation, tests, and project artifacts using concrete evidence. Use when the user explicitly requests cleanup, a cleanup audit, dead-code removal, or documentation consolidation.
---

# Project Cleanup

Reduce unnecessary maintenance and reading effort while preserving required
behavior, useful information and meaningful coverage. Judge success by what
becomes easier to understand and maintain, not simply by deletion count.

## Respect the requested scope

Use this workflow only for explicit cleanup or cleanup-audit requests; ordinary
language is sufficient. Distinguish assessment, proposals and applied cleanup.
For audits, report without edits. For implementation, briefly explain supported
changes, apply them and verify. If findings before deletion were requested,
present them and wait for the user's decision.

Stay within the requested document, directory, subsystem or project scope.
Inspect related consumers as needed; do not expand routine work into project-wide
cleanup. Other skills can perform their own bounded preparation. Removing known
disposable task-created artifacts does not require this full workflow.

Read applicable instructions and inspect existing changes before editing. Preserve
user work and active migrations. Untracked, ignored, old or unfamiliar does not
mean disposable. Resolve consequential uncertainty before deletion; do not treat
analyzer warnings or low reference counts as proof.

## Establish useful removal

Identify the targeted material's purpose, consumers and authoritative location.
Use focused searches and inspect underlying code or content rather than relying
on snippets. For each coherent change, establish the maintenance problem,
supporting evidence, proposed action, useful behavior/information retained, and
any uncertainty that could change the decision.

Choose deletion, consolidation, correction or retention. Stale material may need
updating instead of removal. If evidence is insufficient, retain it and explain
the next useful check. Keep findings proportional; do not inventory every file
that needs no change.

## Code and configuration

Before removing apparently unused code, check relevant indirect consumers:
registries, reflection, string loading, generated imports, framework discovery,
scripts, configuration, serialized references and optional paths. Consider external
consumers of public interfaces; absence of internal callers does not prove disuse.

Compare contracts before merging similar implementations: inputs, outputs, errors,
side effects, ordering, configuration and material performance differences.
Similarity does not establish interchangeable behavior or justify an abstraction.
Removing an unused binding must not remove required initialization or side effects.

Use existing analyzers where helpful, checking their configured scope, entry points
and limitations. Inspect bulk fixes rather than trusting automation. Update
manifests, lockfiles, build registrations, configuration and affected callers when
removing dependencies or options, using established tools.

Preserve supported behavior and compatibility unless removal is authorized.
Separate product decisions, bug fixes and redesign from mechanical cleanup.

## Documentation

Judge each section against the document's agreed purpose and audience. Verify
current-state claims against relevant implementation or configuration. Apply the
existing specialist guidance when substantially rewriting the targeted document:

- **HANDOFF:** essential current-task continuation context; use handoff-docs.
- **PLAN:** necessary instructions for the agreed implementation; use planning.
- **DEBUG:** necessary context for current unresolved bugs; use debugging.
- **ARCHITECTURE:** essential orientation, ownership, relationships and navigation;
  use architecture-docs.

Remove repetition, superseded statements, unnecessary history and detail that
does not serve that purpose. Do not retain material in an active document merely
because it was once accurate. Replace session narratives with the current state.
A completed repair without adequate verification remains unresolved.

Preserve necessary unique evidence before removing its only description. Prefer
its existing authoritative location and precise links over copying explanations.
Do not create archives, overflow files or replacement documents merely to keep
unnecessary material. Historical records can remain useful in their proper place;
age alone does not establish that evidence is disposable.

A concise summary and detailed reference can legitimately serve different needs;
keep only repetition justified by those needs. Do not automatically split or
consolidate documents. Explain consequential moves first and update incoming
links, navigation and cross-references together.

Preserve accurate wording and useful organization. Rewrite stale or confusing
content when warranted, but avoid cosmetic churn. Correctness and human usefulness
take precedence over cache reuse; do not claim cache improvements without data.

## Tests, fixtures and snapshots

Identify the behavior each candidate protects and what regression would make it
fail. Before deleting a test as redundant, compare inputs, assertions, conditions,
execution layers, failure cases and discovery. Shared helpers do not establish
equivalence. Delete only when the requirement no longer applies or retained tests
cover the same behavior, including unique cases, under equivalent conditions.

Preserve useful regression coverage when code moves; retarget tests as needed.
Investigate skipped or failing tests before declaring them obsolete. Weak assertions
can need improvement rather than deletion; do not remove tests to get a pass.
Check fixture, snapshot and data consumers, including convention-based discovery
and generation. For expensive tests, consider setup sharing, frequency and boundaries
before removing valuable coverage. Respect project coverage and CI requirements.

## Apply and verify coherent changes

Use planning for substantial dependent work. Keep small cleanup lightweight and
group changes by a clear reason. Complete affected callers, exports, configuration,
build entries, tests, documentation and links together. Search for dangling
references after removal or relocation. Avoid unrelated formatting, renaming and
features. If a bug appears, use debugging only within the authorized scope.

Use testing-and-validation for execution policy and the smallest relevant checks.
For documentation, inspect retained meaning, accuracy and links; for code,
dependencies or tests, check affected behavior, discovery and integration as
appropriate. A passing suite does not prove that a deleted test was redundant
or an external interface unused. Distinguish pre-existing failures from regressions.

During the existing review, inspect removal evidence, preserved requirements,
remaining duplication and affected references. Fix concrete problems and inspect
the corrections. Stop when supported cleanup within scope is complete and checked;
do not keep rewriting until nothing more can be imagined.

Report what changed and why, material items retained or deferred, verification
limits and any decision needed. Use chat for ordinary findings and the existing
PLAN for substantial planned work; do not replace removed bloat with a new cleanup
report or mandatory checklist artifact unless requested or concretely useful.
