---
name: project-refactoring
description: Refactor existing project code and architecture to address concrete difficulties in understanding, changing, or testing the system while preserving required behavior. Use for substantive code restructuring or changes to component responsibilities, boundaries, state ownership, and dependencies. Ordinary local readability improvements remain covered by readable-code.
---

# Project Refactoring

Improve the structure of an existing system so people can understand,
change, and test it more effectively.

Connect each significant structural change to an observed problem and
a concrete intended improvement. Preserve required behavior and
compatibility throughout the work.

## Establish the objective and scope

Determine whether the user wants an assessment, a plan, implementation,
or a combination. Assessment and planning alone do not authorize code
changes. Continue an already authorized refactor without asking for
approval for routine steps.

Identify the maintenance difficulty the refactor should address.
When the request is broad, inspect the project and recommend focused
priorities grounded in its actual problems.

Prefer understandability and modifiability as general outcomes.
Consider cohesion, coupling, testability, and simplicity where they
support the task. Select relevant attributes rather than attempting
to improve every dimension.

Express success through concrete examples, such as:

- A business rule can change within its owning component.
- A decision can be tested without starting unrelated infrastructure.
- A flow exposes its important decisions and effects clearly.
- A specific unwanted dependency or cycle is removed.

Treat performance, security, reliability, and other additional goals
as explicit requirements with appropriate evidence.

Ask when an unresolved decision materially affects scope, required
behavior, or the target architecture. Do not invent future requirements
to justify restructuring.

## Understand the affected system

Read applicable instructions and relevant existing documentation.
Inspect actual code, callers, tests, configuration, and dependencies.

Trace representative execution and data flows through the affected
area. Identify responsibilities, state ownership, interfaces, and
important side effects.

Use change history, defect history, and structural measurements when
they help explain a problem. Treat code smells and metric thresholds
as investigation clues rather than automatic reasons to edit.

For each significant candidate, identify:

- The concrete location and maintenance difficulty.
- The proposed structural change and why it should help.
- The affected consumers, tradeoffs, and verification needed.

Expand inspection when evidence reveals wider dependencies. Keep
unrelated opportunities outside the current implementation scope.

## Choose a sufficient target structure

Choose the smallest scope that fully addresses the selected problem.
Preserve useful conventions and existing structure.

Organize responsibilities around coherent concepts and decisions.
Make ownership of important state clear. Hide implementation details
that consumers do not need.

Consider moving, extracting, inlining, splitting, or consolidating
code according to the problem. Extraction and consolidation are not
inherently improvements.

Introduce an interface or abstraction when it clarifies a present
boundary, isolates a relevant dependency, or supports an actual
variation. Account for the navigation and conceptual cost it adds.

Do not impose a particular architecture, folder layout, class count,
function length, or design pattern without a project-specific reason.

Distinguish restructuring from feature changes, bug fixes, dependency
upgrades, and public-contract migrations. When several are authorized,
keep their purposes and verification distinguishable.

## Plan and establish protection

Present a proportionate plan before implementation. Use
implementation-planning for coordinated changes or consequential
design choices, reusing the project's existing plan location.

State the intended structure, affected boundaries, acceptance criteria,
and relevant compatibility constraints. Include recovery arrangements
when a migration can leave partial state.

Use project-verification to establish a focused baseline and select
checks. Distinguish existing failures from regressions introduced
by the task.

Reuse existing tests. Add focused characterization tests when
important current behavior is insufficiently captured. Such tests
document what the system does; they do not prove that it is correct.

Identify the observable contracts that matter: outputs, errors,
side effects, ordering, persisted data, public interfaces, and relevant
resource constraints.

Investigate surprising behavior before changing it. Handle a newly
discovered bug according to the task's authorization.

## Implement in verifiable increments

Use readable-code during implementation and the existing self-review.

Make coherent changes that can be checked independently. Keep the
system usable at meaningful intermediate points.

Update affected callers, tests, configuration, and documentation.
For moves and renames, inspect indirect references where relevant,
including registration, reflection, string-based loading, serialized
identifiers, packaging, and public imports.

Prefer suitable existing semantic refactoring tools when they reduce
risk. Inspect their output and verify it; automation does not establish
behavior preservation.

For a substantial migration, consider a temporary adapter or parallel
implementation when it enables safe incremental replacement. Define
how consumers migrate and when obsolete paths and migration machinery
can be removed.

Do not weaken assertions or change expected outputs merely to make
a structural change pass.

## Verify preservation and improvement

Run checks appropriate to the affected boundaries, including relevant
failure and boundary cases. Broaden verification when changes cross
additional components or expose unresolved concerns.

Check the intended structural result as well as executable behavior:
responsibility placement, state ownership, dependency direction,
or isolation of the selected rule.

Add an architectural constraint check when it protects an important
boundary and fits the project. Avoid building a new testing framework
for a small refactor.

Passing tests establish evidence only for their covered conditions.
Distinguish demonstrated structural changes from predicted benefits,
such as faster future development.

Use one focused self-review within the existing task workflow.
Inspect fixes and rerun only checks invalidated by changes.

Update existing architecture documentation when implemented
relationships change; use project-architecture where applicable.

## Finish within the selected scope

Stop when the chosen acceptance criteria are met. A justified decision
to leave a component unchanged is a valid outcome.

Report the problem addressed, significant structural changes,
verification results, tradeoffs, and remaining limitations.

State what remains unverified when necessary checks cannot run.
Keep deferred opportunities separate from completed work.
