---
name: project-cleanup
description: Identify and remove unnecessary, redundant, or obsolete code, configuration, documentation, tests, and project artifacts using concrete evidence. Use when the user explicitly requests cleanup, a cleanup audit, dead-code removal, or documentation consolidation.
---

# Project Cleanup

Reduce unnecessary maintenance and reading effort while preserving
required behavior, useful information, and meaningful test coverage.

Judge cleanup by what becomes easier to understand and maintain.
A smaller project is useful only when the removed material is
unnecessary or its purpose is preserved elsewhere.

Run this workflow only when the user explicitly requests cleanup or a
cleanup audit. A natural-language request, including a full-project cleanup
request, is sufficient; the user does not need to name this skill. Automatic
selection does not authorize cleanup beyond the requested scope.

Other skills may perform their own scoped cleanup without invoking this
workflow. An ordinary handoff request uses project-handoff for bounded
preparation; it does not request a whole-project cleanup.

## Follow the requested scope

Determine the target and whether the user requests an audit, proposals,
or applied cleanup. Use the conversation and existing authorization.

- For an audit or review, inspect and report without changing files.
- For cleanup implementation, identify supported changes, briefly
  explain the approach, apply them, and verify the result.
- When the user requests findings before deletion, present those
  findings and wait for their decision.

Do not add an approval checkpoint when implementation is already
authorized. Ask only when a missing decision materially affects
correctness or scope.

Follow the requested scope: a document, directory, subsystem, current
changes, or the whole project. Inspect related files when necessary to
establish usage or complete an authorized change.

For ordinary coding work, use readable-code and the existing
self-review. Do not turn every implementation task into a project-wide
cleanup.

Removing disposable artifacts created during a task remains routine
cleanup; it does not require this full procedure.

## Establish the current state

Read applicable project instructions and inspect relevant existing
changes before editing. Preserve user work and distinguish it from
changes made for this cleanup.

Understand how the targeted material is used:

- Code entry points, callers, exports, registrations, and side effects.
- Build, deployment, CI, packaging, and configuration references.
- Documentation audiences, authoritative sources, and incoming links.
- Test discovery, fixtures, assertions, and protected behavior.

Use targeted searches and existing project tools to find candidates.
Inspect the underlying material rather than judging search snippets
alone.

Analyzer warnings, low reference counts, age, and unfamiliar naming
are leads. Establish what they mean in this project before acting.

An untracked or ignored file is not necessarily disposable.

## Make findings concrete

For each proposed change or coherent group, establish:

- The affected file, symbol, section, or artifact.
- Why it is unnecessary, obsolete, misleading, or redundant.
- The evidence supporting that conclusion.
- The proposed action and what preserves its useful purpose.
- Any uncertainty that could change the decision.

Choose among deletion, consolidation, correction, and retention.
Stale material may need updating rather than removal.

Distinguish supported findings from unresolved candidates. When evidence
is insufficient, retain the material and explain the useful next check.

Keep findings proportional. Use a short table or grouped list when it
helps review; avoid exhaustive inventories of files that need no change.

## Code and configuration

Before deleting apparently unused material, check relevant indirect
usage: string lookups, registries, reflection, generated imports,
framework discovery, configuration, scripts, and optional execution paths.

Consider consumers outside the repository when the material is exported,
packaged, documented, or otherwise part of a supported interface.
No internal callers does not establish that a public interface is unused.

Check whether apparent leftovers belong to active work or an unfinished
migration when the available project context suggests this.

Before consolidating implementations, compare their contracts and
meaningful differences: inputs, outputs, errors, side effects, ordering,
configuration, and relevant performance characteristics.

Similar-looking implementations may serve different requirements.
Preserve those requirements when choosing a surviving implementation.

Inspect expressions whose results appear unused. Removing a binding
must not accidentally remove required initialization or another effect.

Use existing analyzers when useful. Check their configured entry points,
scope, generated inputs, and known limitations before accepting results.
Inspect bulk fixes rather than treating them as proof of safe removal.

When removing dependencies or options, update the necessary manifests,
lockfiles, scripts, configuration, and documentation using established
project tools.

Preserve supported behavior and compatibility unless their removal is
authorized. Flag product decisions separately from routine cleanup.

Use the readable-code skill when modifying code. Avoid introducing
abstractions solely to eliminate superficial repetition.

## Documentation

Identify each document's purpose and audience before pruning it.
Compare current-state claims against the implementation and relevant
configuration.

Consolidate repeated explanations into an appropriate authoritative
location. Preserve useful distinctions, examples, decisions, exceptions,
and operational instructions before removing a duplicate.

A summary and a detailed reference can legitimately cover the same topic.
Keep repetition that helps readers use a document independently when
that benefit justifies it.

Replace removed explanations with useful references where needed.
Update incoming links, navigation, and affected cross-references.

Distinguish current instructions from proposals, historical records,
completed plans, and handoff context. Age or disagreement with current
implementation alone does not make a historical record disposable.

Preserve the existing organization unless restructuring is requested
or necessary to complete the agreed consolidation. Explain consequential
moves before applying them.

Use project-architecture or project-handoff when the cleanup requires
substantial rewriting of those documents.

Preserve accurate wording and stable organization where useful.
Rewrite freely when needed for accuracy or understanding. Cache reuse
is secondary; do not claim cache-hit improvements without measurement.

## Tests, fixtures, and snapshots

Evaluate what behavior a test protects and what regression would make
it fail.

Before declaring tests redundant, compare their inputs, assertions,
configuration, execution layers, failure paths, and discovery conditions.
Shared helpers or calls to the same function do not establish equivalence.

For a proposed deletion, establish that:

- The protected requirement is no longer applicable; or
- Remaining tests protect the same behavior under equivalent relevant
  conditions, including any unique assertions or failure cases.

Preserve useful regression coverage when production code moves or is
consolidated. Update the test's target when its requirement still applies.

Inspect skipped or failing tests before deciding they are obsolete.
They may represent an unresolved defect, supported platform, or temporary
environment limitation.

Treat weak assertions as candidates for improvement when the underlying
requirement remains valuable. Do not delete tests merely to obtain a
passing suite.

Check fixture, snapshot, and test-data consumers before removing them,
including convention-based discovery and generation workflows.

For test-cost complaints, consider setup sharing, execution frequency,
and better test boundaries before deleting valuable coverage. Changes
to CI gates or coverage expectations require support from the requested
scope and project requirements.

## Apply coherent changes

For substantial cleanup, use implementation-planning to organize
dependent steps and validation. Keep small cleanups lightweight.

Group changes by a clear reason so humans can review them independently.

Complete the affected relationships together: callers, exports,
configuration, build entries, tests, documentation, and links as relevant.
Search again for dangling references after removal or relocation.

Keep behavior changes distinct from mechanical cleanup. If investigation
reveals a bug, report it and use debugging when diagnosis or repair is
within the authorized scope.

Avoid mixing unrelated renaming, formatting, redesign, or feature changes
into cleanup.

Do not create replacement documents, wrappers, aliases, or abstractions
unless they serve a concrete need. Cleanup should not recreate the same
maintenance burden in a different form.

## Verify and report

Choose checks from the actual changes:

- Code or configuration: relevant imports, builds, type checks, tests,
  or execution paths.
- Tests: expected discovery, remaining assertions, and affected behavior.
- Documentation: retained information, factual accuracy, commands,
  links, and navigation.
- Dependencies or generated artifacts: relevant installation, build,
  or regeneration behavior.

Use established project tools. A passing suite does not by itself prove
that a removed test was redundant or that an external interface was unused.

Distinguish pre-existing failures from failures introduced by cleanup.
Report checks that could not run and what remains unverified.

Use the existing focused self-review to inspect the changes, deletion
evidence, preserved behavior and information, and dangling references.
Do not add a separate review cycle.

Stop when the supported cleanup within scope is complete and checked.
Further changes need concrete evidence; do not keep rewriting until
nothing more can be imagined.

Report concisely:

- What was removed, consolidated, or corrected, and why.
- Important candidates retained or deferred, with the reason.
- Verification results and remaining limitations.
- Any decision still needed from the user.

Do not require a new cleanup report file. Use chat for ordinary findings
and an existing docs/PLAN.md when substantial planned work warrants it.
Create another persistent record only when requested or clearly useful.
