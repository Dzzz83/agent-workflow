---
name: planning
description: Create grounded, reviewable implementation plans before changing code. Use when the user requests a plan or when implementation involves multiple dependent steps, consequential design choices, or uncertainty that needs investigation.
---

# Planning

Turn the agreed discussion into instructions a fresh agent can implement
correctly without repeating that discussion. Preserve the intended outcome,
necessary decisions, dependencies and evidence of success. Planning alone does
not authorize implementation.

## Agree on manageable scope

Start from the user's objective, constraints and decisions already made. Assess
whether the work forms a coherent deliverable that can be implemented and
meaningfully verified. Independent outcomes, unresolved consequential decisions
and speculative dependencies are reasons to examine scope, not automatic reasons
to split every task.

If scope is too broad, explain the concrete concern and propose a smaller first
deliverable that advances the broader objective. Agree on the reduction before
drafting; do not silently omit requirements. Do not add approval steps for
routine work within already agreed scope.

Consolidate settled decisions rather than reopening alternatives or adding
features, dependencies, configuration or restructuring. Raise a decision again
only when concrete new evidence affects correctness or feasibility. Include
rationale only when omitting it could cause an incorrect implementation.

## Ground only what implementation needs

Read applicable instructions and relevant portions of the existing plan,
documentation, code, callers, configuration and tests. Reuse reliable findings
from the discussion; inspect only what is needed to confirm the approach, affected
interfaces, file locations, dependencies and verification commands. Distinguish
existing components from proposed additions.

Do not restart research or broad project exploration merely because the user
asks to write the plan. Investigate only gaps that materially affect correctness,
feasibility or scope. Mark confirmed facts, assumptions and unknowns accurately;
do not invent details or present dependent steps as settled while their basis
remains unresolved.

Resolve consequential behavior, contract or architecture decisions with the
user when needed. Leave routine implementation choices open. If a material
unknown prevents a sound implementation plan, explain the gap and agree on a
bounded investigation first. State its question, evidence needed and how the
answer determines the next decision. Use a reproduction or prototype only when
necessary to resolve that uncertainty and within the authorized scope.

## Write the execution instructions

Include only sections that carry information needed for correct implementation:

- **Outcome and scope:** required behavior, exclusions and essential constraints.
  Define observable success; a successful build alone may not establish it.
- **Required decisions:** agreed choices the implementer must respect, with brief
  rationale only where necessary. Avoid repeating the discussion or alternatives.
- **Ordered steps:** the intended change, relevant files/components/interfaces,
  dependencies, step-specific constraints and evidence of completion.
- **Blockers and approval gates:** only unresolved conditions or decisions that
  actually prevent the work or its next authorized transition.
- **References:** precise supporting document sections needed for execution.

Each step should produce a meaningful, checkable result. Keep related code,
tests, configuration and documentation together when they serve the same
increment. Avoid giant steps hiding consequential choices and tiny steps
narrating individual edits. Use examples, signatures or pseudocode only to
resolve important ambiguity; do not write the implementation into the plan.

Specify verification appropriate to the affected behavior, including relevant
failure and boundary cases. For commands, identify the working directory,
required environment and expected result. Include compatibility or performance
checks when material, and recovery or rollback for operations that can leave
partial state. Identify any prerequisite preventing verification. Describe these
as planned checks, not checks already performed.

## Save and maintain the plan

Use a brief inline plan for small tasks. Save or update `docs/PLAN.md` for complex
work, work continuing across sessions, or an explicit request; use another path
when requested. If a small task grows into continuing or complex work, save then.
Read an existing plan first, preserving useful structure and unrelated active
work. Do not overwrite an unrelated plan.

Link to existing authoritative documentation rather than copying it: DEBUG.md or
its equivalent for diagnosis and failed approaches, architecture/specifications
for established contracts, operations for reusable instructions, and verification
records for measured results. Proposed changes to those contracts or procedures
belong in the plan when needed to define the implementation.

Update affected steps instead of appending session reports or regenerating
unchanged content. Keep completed items only as brief status entries needed to
understand remaining work. Mark completion only after verification; distinguish
deferred and unverified work. Keep changed requirements and blockers visible
where they affect execution. When resuming, compare relevant plan assumptions
with current project state and record reasons for consequential changes briefly.

Plan length follows agreed scope, without a universal word cap. Exclude history,
completion narratives and unnecessary detail. Do not create overflow documents
to retain material that does not help implementation.

## Review and deliver

Perform one focused review: does every requirement have work and verification;
are decisions, interfaces and dependencies consistent; are consequential unknowns
and failure conditions addressed; and can a fresh agent execute the deliverable
without repeating the discussion? Remove paragraphs that neither define necessary
work, constrain execution nor establish success. Fix concrete gaps or conflicts
and inspect the corrections.

Present the inline plan or saved path with a brief explanation of consequential
decisions and remaining questions. For planning-only requests, stop after
presenting and saving the plan as applicable; do not begin implementation.
