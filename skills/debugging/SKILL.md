---
name: debugging
description: Investigate bugs, test failures, and unexpected behavior using evidence and focused experiments; implement and verify repairs when requested. Use for diagnosis, troubleshooting, root-cause analysis, or bug-fixing requests. Maintain the current investigation in docs/DEBUG.md.
---

# Debugging

Establish what failed, explain why with supporting evidence, and implement
a complete, correct repair when authorized.

Make the investigation understandable to a human reviewer. Distinguish
observations, hypotheses, conclusions, and verification gaps.

## Follow the requested scope

Determine whether the user requests diagnosis, repair proposals, or
implementation. Use the conversation and existing authorization.

- For diagnosis, investigate and report findings without implementing
  a permanent repair.
- For diagnosis and proposals, explain the supported cause and recommend
  an approach, including meaningful alternatives or tradeoffs.
- For a repair request, investigate as needed, implement the justified
  fix, and verify it without adding an approval checkpoint.

When continuing from an existing diagnosis, check whether its evidence
still applies. Do not repeat valid work or assume an earlier conclusion
is correct merely because it was documented.

Prefer a complete, correct fix. Implement a workaround only when the user
explicitly requests or authorizes it. Describe its limitations and the
underlying issue that remains.

If the correct repair is blocked or requires a consequential change in
scope, explain the evidence and the decision needed. Do not silently
substitute a workaround or expand into unrelated redesign.

Diagnosis can include focused tests and temporary, reversible diagnostic
changes within the authorized environment. Keep these distinct from a
permanent repair and remove them when no longer needed.

## Maintain docs/DEBUG.md

Use `docs/DEBUG.md` relative to the project root, not the current shell
directory. Respect an explicitly requested alternative destination.

Read the existing file before writing. Determine whether the request
continues the same investigation or starts a new bug.

- For the same bug, reconcile and update the existing investigation.
- For a new bug, rewrite the file around the new investigation rather
  than appending an expanding history of unrelated bugs.
- Before replacing an unfinished investigation, preserve its essential
  unresolved context and references in an appropriate existing record.
  Clarify only when competing active work makes replacement ambiguous.

Create or update the file early, including for diagnosis-only requests.
Record unknowns honestly instead of waiting for a complete diagnosis.

Update it when evidence, conclusions, decisions, or the next useful step
materially change. Do not write after every tool call.

After diagnosis or repair, leave the final state available until the
next investigation replaces it.

Use these sections, adapting their detail to the task:

### Problem and scope

Record expected and actual behavior, relevant environment, affected
versions or configuration, and whether implementation is authorized.

### Reproduction

Record the steps or command, prerequisites, observed failure, and whether
reproduction is reliable, intermittent, or unavailable.

### Evidence and investigation

Record relevant observations, code locations, experiments, results, and
the explanations those results support or rule out.

### Current conclusion

Explain the supported causal chain or remaining possibilities. Separate
confirmed findings from inferences and unanswered questions.

### Repair

Record the proposed or implemented fix, why it addresses the cause, and
consequential decisions. Mark an authorized workaround explicitly.

### Verification and continuation

Record checks actually run, results, remaining limitations, current
status, and the next useful action when work remains.

Keep the document concise and understandable without the chat. Record
evidence and decisions rather than a transcript or exhaustive reasoning
narrative. Use repository-relative paths and meaningful symbols.

Reference useful artifacts instead of copying large logs. Include the
small excerpts needed to support conclusions. Exclude secret values.

Preserve accurate sections during updates. Rewrite stale or confusing
material whenever that improves the document. Cache reuse is secondary
to accuracy and usefulness; do not claim improved cache hits without
measurement.

## Establish the actual failure

Read the supplied report, logs, stack traces, and relevant project
instructions before proposing a cause.

Identify the expected behavior from requirements, established contracts,
tests, or the user's description. Do not assume that current behavior
or an existing test necessarily expresses the intended contract.

Inspect the relevant implementation, callers, configuration, and tests
to understand the failing path and its dependencies.

Check recent code, dependency, configuration, input, or environment
changes when relevant. Treat timing correlations as leads, not proof.

Distinguish the reported failure from incidental warnings, downstream
errors, and unrelated problems.

Use available project evidence before asking the user for information.
Ask for missing observations or decisions that materially affect the
investigation; do not require the user to identify the faulty code.

## Build a useful reproduction

Seek a focused way to detect the specific reported failure and later
evaluate the repair.

Reuse an existing failing test when suitable. Otherwise choose the
simplest useful method: a targeted test, CLI invocation, request replay,
small harness, or documented manual procedure.

Verify that it exercises the reported failure rather than a different
nearby problem. Capture the actual result before changing the behavior
when practical.

Reduce irrelevant inputs, setup, and components while preserving the
failure. Keep enough of the original scenario to check that a minimized
case still represents the real problem.

For intermittent failures, record the conditions and observed frequency.
Use bounded repeated trials or controlled timing when useful. Account
for diagnostic changes that may alter timing or hide the failure.

For performance problems, establish a representative measurement and
baseline. Use profiling or other relevant measurements to locate the
cost rather than relying on intuition.

If reproduction is unavailable, continue with the available evidence.
Document what was attempted, what can be concluded, and what additional
observation would resolve the uncertainty.

Do not invent certainty or run an open-ended reproduction search.

## Test explanations with evidence

Form specific, testable explanations grounded in observations. Consider
plausible alternatives when the cause is ambiguous without inventing a
fixed number of hypotheses.

For each important hypothesis, identify an observation or experiment
that could support or contradict it.

Prefer checks that distinguish competing explanations. Change one
relevant factor at a time where practical so the result is interpretable.

Trace incorrect values, state transitions, and control flow to their
origin. Where components interact, examine the relevant inputs, outputs,
configuration, and ownership boundaries.

Compare failing and working cases when the differences can narrow the
cause. Verify framework or dependency behavior against the relevant
version when that behavior matters to the explanation.

Use targeted debugger inspection, logs, traces, or other instrumentation.
Each probe should answer a question; avoid indiscriminate logging.

Record negative results and their limits. A failed experiment rules out
only what its conditions actually tested.

Do not stack speculative fixes. When attempts fail or stop producing
useful information, reconsider the assumptions, experiment quality,
environment, and causal model before making further changes.

Do not infer an architectural defect solely from a fixed number of
failed attempts.

## Produce a reviewable diagnosis

Explain how the triggering conditions lead through the implementation
or environment to the observed failure.

Support the explanation with concrete observations and relevant code
locations. Identify multiple contributing factors when the evidence
supports them.

A plausible code path is an inference until the available evidence
establishes its role. A passing test or disappearing symptom alone does
not prove the proposed causal explanation.

When evidence is incomplete, state the strongest supported conclusion,
remaining alternatives, and the check needed to distinguish them.

For diagnosis-only requests, update DEBUG.md and report the findings,
recommended next step, and verification limits. Stop before implementing
the repair.

## Implement the justified repair

When authorized, briefly explain the intended repair and why it follows
from the findings.

Make the smallest coherent change that fully addresses the defect.
Include necessary changes across affected components; minimal does not
mean the fewest changed lines.

Use the `readable-code` skill during implementation. Use
`implementation-planning` when the repair requires consequential design
choices or multiple dependent steps.

Preserve intended behavior outside the defect. Avoid unrelated cleanup,
speculative generalization, or broad refactoring.

Do not suppress errors, weaken assertions, skip required behavior, or
add retries merely to make the symptom disappear. Such changes require
a behavioral justification and must satisfy the user's intended result.

If a user-proposed repair conflicts with the evidence or contract,
explain the conflict before implementing it.

## Verify the repair and finish

Recheck the original failure scenario after the repair.

Where practical, add or reuse a regression test that fails for the
original defect and passes with the repair. Confirm that its assertion
checks the intended result rather than merely the absence of an error.

Use the project's established test boundaries and tools. Do not
introduce a new framework solely to satisfy this workflow.

Check relevant neighboring cases and affected existing behavior.
Choose these from the defect and change scope rather than a generic
edge-case checklist.

For intermittent or performance failures, report the trial conditions,
measurements, and limits of the result. A successful run does not prove
an intermittent failure is impossible.

If verification contradicts the diagnosis, return to investigation.
Remove unsuccessful task-created experimental changes when appropriate;
preserve user changes and useful evidence.

Use the existing focused self-review to inspect correctness,
readability, maintainability, and whether the repair addresses the
supported cause. Do not add a separate review cycle.

Remove disposable harnesses, temporary instrumentation, and other
unneeded task artifacts. Keep useful regression tests and DEBUG.md.

Update DEBUG.md with the final diagnosis, repair, actual verification
results, and unresolved limitations.

Report the outcome concisely, including the document path and whether
the work is diagnosed, repaired and verified, or still inconclusive.
Do not claim resolution when necessary verification remains unavailable.
