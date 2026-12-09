---
name: readable-code
description: Write and refine code so humans can understand, review, and maintain it. Use when implementing features, fixing bugs, or refactoring code, with particular attention to naming, responsibilities, control flow, data flow, and unnecessary complexity.
---

# Readable Code

Write code that helps a human understand what it does, why it is structured
that way, and how to change it safely. Apply these criteria during
implementation and the existing self-review.

## Understand the context

Before editing, read the applicable project instructions and enough nearby
code, callers, and tests to understand the relevant responsibilities,
contracts, and conventions.

Identify the requested behavior and the constraints the implementation must
respect. Investigate uncertainty that could materially affect correctness
or design.

## Make responsibilities clear

Organize code around coherent responsibilities. Keep behavior that needs
to be understood or changed together close together.

Give functions and modules a purpose that can be explained plainly.
Separate responsibilities when doing so makes the code easier to follow,
test, or change.

Extract a helper when it names a meaningful concept, isolates a coherent
operation, or hides details the caller does not need. Keep logic inline
when extraction would merely move the same complexity elsewhere and force
readers to navigate between fragments.

Follow the project's organization and conventions. Avoid unrelated
restructuring.

## Use names that communicate meaning

Choose names that communicate domain meaning, purpose, and relevant effects.
Use consistent vocabulary and avoid unfamiliar abbreviations.

Make booleans read as predicates. Distinguish timestamps from durations,
include units or coordinate frames where ambiguity matters, and distinguish
unvalidated input from validated values.

Name collections for their contents or purpose. Keep names concise where
the surrounding context already supplies meaning.

Preserve external contracts. Rename within scope when a name is misleading
or materially obscures understanding.

## Make execution easy to follow

Express the main flow so readers can follow inputs, decisions, state
changes, side effects, and outputs.

Use explicit branches or intermediate values when they make a dense
expression easier to understand. Reduce nesting when it obscures the
normal path or error handling.

Keep dependencies, mutations, and execution order apparent where they
affect behavior. Avoid helpers whose names conceal significant side effects.

Use idiomatic language features when they improve comprehension.
Choose clarity over compactness; judge the result in context rather than
by line count.

## Introduce complexity for a concrete reason

Implement the requested behavior without speculative features,
configuration, dependencies, or extension points.

Introduce classes, interfaces, composition, inheritance, or other
abstractions when they clarify a present responsibility, dependency,
invariant, or variation.

Reuse existing behavior where its meaning and contract fit. Extract shared
logic when it represents a coherent concept; similar-looking code alone
does not establish that it belongs in one abstraction.

Preserve necessary complexity. Understand validation, error handling,
concurrency, compatibility, and performance constraints before simplifying
the code that implements them.

## Explain intent where code cannot

Use comments to explain non-obvious reasons, constraints, invariants,
or tradeoffs. Preserve explanations that future maintainers need.

Improve confusing code before adding a comment that merely narrates it.
Document public contracts and usage according to project conventions.

Keep tests understandable: make the scenario, action, and expected
behavior easy to identify.

## Keep the change reviewable

Keep edits focused on the requested task. Avoid mixing functional changes
with unrelated renaming, formatting, or cleanup.

For behavior-preserving refinements, account for outputs, errors, side
effects, ordering, public interfaces, and relevant performance constraints.

Preserve concurrent user changes. Remove unused code introduced by your
own changes when appropriate.

## Check the result once

Use the task's existing self-review to inspect these criteria; do not add
a separate automatic review cycle.

For each proposed refinement, identify the specific code, the concrete
comprehension or maintenance problem, and a proportionate improvement.
Leave clear code alone and accept equally readable alternatives.

Inspect any fixes and run the relevant checks. Rerun earlier checks when
changes invalidate their results. Passing tests supports correctness but
does not by itself establish readability or complete behavior preservation.

Report meaningful design choices, verification results, and unresolved
limitations concisely. Avoid a checklist recital for routine work.
