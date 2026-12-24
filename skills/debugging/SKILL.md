---
name: debugging
description: Investigate bugs, test failures, and unexpected behavior using evidence and focused experiments; implement and verify repairs when requested. Use for diagnosis, troubleshooting, root-cause analysis, or bug-fixing requests. Save substantial or continuing investigations in docs/DEBUG.md, or when explicitly requested.
---

# Debugging

Establish what failed and why using evidence. Implement and verify a complete
repair when authorized; keep investigation and documentation proportional.

## Respect scope

Use the conversation to distinguish diagnosis, proposals and repair requests.
Diagnosis permits focused tests and temporary reversible instrumentation, not a
permanent repair. For proposals, explain the supported cause and recommend an
approach with consequential tradeoffs. For repair requests, investigate, fix and
verify without redundant permission questions.

Prefer a complete correct repair. Use a workaround only with explicit user
authorization, explaining limitations and the unresolved defect. If repair is
blocked or needs consequential scope changes, explain the evidence and decision
needed; do not substitute a workaround or unrelated redesign. Explain conflicts
between a proposed repair and the intended contract before implementing it.

## Establish the failure

Read the report, relevant instructions, logs and failing path, including callers,
configuration and tests. Determine expected behavior from requirements, established
contracts or the user; neither current code nor existing tests necessarily define
correct behavior. Separate the reported failure from incidental warnings and
downstream symptoms. Use available evidence before asking the user to locate code.

Check relevant recent changes without treating timing correlation as proof.
When resuming a diagnosis, verify its assumptions and evidence still apply;
reuse valid work rather than repeating it or trusting documented conclusions blindly.

Seek the smallest useful reproduction that retains the real failure. Prefer an
existing failing test; otherwise use a targeted invocation, replay, harness or
manual procedure. Capture the failure before changing behavior when practical.
Validate that reduced cases still represent the reported problem.

For intermittent failures, use bounded trials and record conditions and frequency;
instrumentation may alter timing. For performance, measure a representative
baseline and profile the cost. If reproduction is unavailable, continue from
available evidence, explaining attempts, limits and the missing observation.
Do not conduct an open-ended search merely to produce a reproduction.

## Distinguish explanations

Form testable hypotheses from observations. Choose probes that distinguish
plausible alternatives; change one relevant factor at a time where practical.
Trace incorrect values, state transitions and control flow to their origin,
checking ownership boundaries and relevant dependency versions. Compare working
and failing cases when informative. Each log, trace or debugger probe should
answer a question rather than collect indiscriminate output.

A negative experiment excludes only what its conditions tested. Do not stack
speculative fixes. If attempts stop producing information, reconsider assumptions,
experiment quality, environment and the causal model. A fixed number of failed
attempts does not establish an architectural defect.

Explain the supported chain from trigger to failure with concrete observations
and code locations. Separate confirmed causes, contributing factors, inferences
and unknowns. A plausible path or disappearing symptom alone does not prove a
cause. When evidence is incomplete, identify remaining explanations and the next
check that would distinguish them. For diagnosis-only requests, report and stop
before implementing a permanent repair.

## Repair and verify

When authorized, briefly explain the repair and why it addresses the findings.
Make the smallest coherent change that fully fixes the defect across affected
components. Use planning for consequential design choices or
multiple dependent steps. Preserve unrelated behavior and user changes; avoid
speculative generalization and broad cleanup.

Do not hide errors, weaken assertions, skip required behavior or add retries
just to remove symptoms. Changes need a behavioral justification consistent with
the intended result. Apply readable-code during implementation and the existing
self-review; do not add another review cycle.

Use testing-and-validation for focused checks with established project tools.
Recheck the original failure and relevant affected boundary cases. Where practical,
reuse or add a regression test that fails for the defect and passes for the repair,
asserting the intended outcome. Report intermittent/performance trial conditions
and limits; one successful run does not prove an intermittent failure impossible.
If verification contradicts the diagnosis, return to investigation. Remove failed
task-created experimental changes while preserving user work and useful evidence.

## Maintain only active investigation context

Use project-root `docs/DEBUG.md` for substantial or continuing investigations or
when explicitly requested; honor another requested path. Small self-contained
bugs can be reported in chat. Read the existing record before updating it.
Create it early when warranted and revise when findings or next steps materially
change, not after every tool call.

Keep only current unresolved bugs and the absolute minimum context necessary to
investigate them or verify their resolution. Every retained detail must help
reproduce the failure, support a current finding, avoid a relevant failed approach,
or choose or verify the next action. Exclude anything that serves none of these
purposes. For each active bug retain:

- Expected versus actual behavior and relevant environment or authorization limits.
- Reproduction or precise evidence locations and necessary prerequisites.
- Supported findings, their limitations and relevant ruled-out approaches that
  prevent repeating unsuccessful work; omit the chronology of attempts.
- Remaining uncertainty, verification gaps and the next discriminating check.

Update existing findings instead of appending session narratives. Consolidate
repeated conclusions and replace superseded hypotheses. Link artifacts and
verification records instead of copying logs, experiment inventories or completed
check reports. Include only small excerpts needed to support a finding; no secrets.

Remove a resolved bug after the repair and relevant verification establish its
resolution. An implemented but unverified repair remains open. Before removal,
preserve necessary unique evidence in its appropriate existing record; do not
create an archive or overflow file merely to retain unnecessary history. Preserve
other active bugs and clarify only if competing work makes replacement ambiguous.

During the existing final review, check every retained section for necessity,
remove resolved issues, historical narratives and duplication, and inspect the
edits. Do not add a size checker, universal word cap or extra review cycle.
If no current bugs remain, leave only a brief statement that no unresolved bugs
are recorded. Report unresolved findings, verification limits and the document
path when used.
