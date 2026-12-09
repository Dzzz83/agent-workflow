---
name: implementation-planning
description: Create grounded, reviewable implementation plans before changing code. Use when the user requests a plan or when implementation involves multiple dependent steps, consequential design choices, or uncertainty that needs investigation.
---

# Implementation Planning

Produce a plan that a human can review and an agent can execute.
Make the intended outcome, important decisions, sequence of work,
and evidence of success clear before implementation begins.

Keep planning effort proportional to the task. A small change may need
only a short explanation and one concrete step.

## Ground the plan in the project

Read the applicable instructions, existing plans, and relevant project
documentation. Inspect enough code, callers, configuration, and tests
to understand how the affected parts work together.

Identify existing behavior and conventions the work should build on.
Verify file paths, interfaces, dependencies, and commands before
presenting them as established facts.

Distinguish existing components from proposed additions. Mark assumptions
and unknowns explicitly instead of filling gaps with invented details.

Investigate questions whose answers could materially change the approach.
Ask the user only when the project and available context cannot resolve
a decision that materially affects scope or correctness.

## Define the intended outcome

Explain what the work should accomplish and why it is needed.

State the relevant requirements, constraints, and scope boundaries.
Preserve decisions the user has already made.

Describe success as observable behavior. For internal changes, identify
how tests, measurements, or another focused check can demonstrate the
intended result.

Keep acceptance criteria specific enough to distinguish a working result
from code that merely builds or appears complete.

## Choose and explain the approach

Describe the proposed approach and how it fits the existing project.

Record consequential design decisions and their reasons. Compare
alternatives when they involve a meaningful tradeoff; recommend an
approach instead of leaving the reader with an unresolved menu.

Avoid speculative features, dependencies, configuration, or restructuring.
Include additional complexity only when the requested behavior or an
established constraint justifies it.

Resolve decisions that would otherwise force the implementer to guess
about behavior, contracts, or architecture. Leave routine implementation
choices open when several options are equally reasonable.

## Turn the approach into coherent steps

Organize the work in dependency order. Each step should produce a
meaningful result that can be checked.

For each step, include the details needed to execute it:

- The intended change and relevant files, components, or interfaces.
- Prerequisites or dependencies on earlier work, where applicable.
- Important behavior, constraints, or decisions specific to the step.
- The verification that will establish its result.

Keep related implementation, tests, configuration, and documentation
together when they serve the same deliverable.

Split work where doing so produces a useful, independently verifiable
increment. Avoid both broad steps that conceal substantial decisions
and tiny steps that merely narrate individual editing actions.

Use signatures, examples, or pseudocode when they resolve an important
ambiguity. Avoid writing the implementation into the plan.

## Handle uncertainty explicitly

Separate confirmed facts, working assumptions, and unresolved questions.

When an unknown could invalidate later steps, put the investigation
before the work that depends on it. State what must be learned and how
the finding will affect the plan.

Use a focused reproduction, experiment, or prototype when it is the
appropriate way to resolve uncertainty. Describe its question, scope,
and success criteria.

Do not present dependent implementation details as settled while the
underlying decision remains unresolved.

## Plan verification with the work

Identify checks appropriate to the changed behavior and project toolchain.
Reuse existing tests and verification procedures where practical.

Cover relevant failure conditions and boundary cases alongside the normal
path. Include compatibility or performance checks when the change makes
them material.

For verification commands, specify the working directory, necessary
environment or prerequisites, and the result that would indicate success.

Distinguish expected outcomes from observed results. Do not invent test
counts, output, or successful execution.

Record necessary verification that cannot yet be specified or performed,
including what must be resolved before it can run.

For migrations or operations that can leave partial state, include
relevant recovery or rollback steps.

## Write the project plan

Save the plan to `docs/PLAN.md` relative to the project root unless the
user specifies another location.

Read an existing plan before editing it. Update the relevant work while
preserving useful structure, decisions, and progress. Do not overwrite
an unrelated active plan.

Preserve accurate goals, constraints, decisions, and step descriptions
during progress updates. Update affected steps instead of regenerating
the plan.

Keep supplementary progress notes and administrative metadata near the
end when the existing structure permits. Keep blockers, changed
requirements, and information needed to execute a step visible where
they matter.

Make the document understandable without relying on conversation history.
Include the relevant context and link to existing project documentation
instead of duplicating it unnecessarily.

Use a structure proportional to the work. Typical sections are:

- Goal and acceptance criteria.
- Relevant context, scope, and constraints.
- Proposed approach and significant decisions.
- Ordered implementation steps with verification.
- Assumptions, open questions, and risks.

Include only sections that carry useful information. Keep essential
requirements visible rather than burying them in a long background section.

## Check the plan before handing it over

Perform one focused check of the completed plan:

- Does every requirement have corresponding work and verification?
- Are the steps grounded in the actual project?
- Are dependencies, interfaces, and decisions consistent across steps?
- Could unresolved assumptions invalidate the proposed approach?
- Are the important failure conditions addressed?
- Is the detail sufficient without becoming an implementation transcript?

Fix concrete gaps and contradictions before presenting the plan.
Check that the corrections resolve the identified issues.

Link the saved plan and briefly explain the approach, consequential
decisions, and any remaining questions.

## Respect the planning and implementation boundary

If the user requests planning only, save and present the plan, then stop.
Planning alone does not authorize implementation.

If the user has already authorized planning followed by implementation,
continue within that scope without adding another approval step.

When resuming an existing plan, compare it with the current project state
before relying on it. Update affected steps when discoveries change the
approach, and record the reason for consequential changes.

Keep progress truthful: mark work complete only after its result has been
verified, and distinguish completed work from deferred or unverified work.
