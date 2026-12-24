---
name: testing-and-validation
description: Select, run, and interpret focused project checks using the project's established environment and verification tools. Use when preparing or performing tests, builds, linting, static analysis, or other project validation during implementation, debugging, refactoring, or requested verification.
---

# Testing and Validation

Establish whether the changed behavior works using checks appropriate
to the change. Preserve the project's environment, runner, and reporting
requirements, and distinguish successful execution from incomplete or
inconclusive evidence.

## Establish what needs verification

Identify the behavior affected by the task.

Inspect existing tests, scripts, CI configuration, and relevant project
documentation to find the established checks.

Choose checks according to the actual change:

- Changed behavior and relevant failure or boundary cases.
- Affected interfaces, configuration, or integration paths.
- Compilation, type checking, linting, or other structural checks
  when relevant.
- Focused runtime or manual checks when automated checks do not
  establish the required behavior.

A successful build does not establish runtime correctness. A passing
unit test does not establish every affected integration path.

Run the smallest set of existing checks that covers changed behavior, relevant
failure/boundary cases and affected callers or integrations. Do not run unrelated
suites or introduce tools merely to appear comprehensive. Expand only for concrete
failures, affected shared dependencies, project requirements or unresolved risk;
state the reason first. Stop once affected checks pass.

When describing a plan rather than executing work, identify proposed
checks without presenting them as completed.

## Reuse valid evidence

Reuse previous results while the relevant code, dependencies, configuration,
environment and test conditions remain unchanged. Rerun only checks invalidated
by changes or new evidence; do not rerun just to refresh a report.

Add or update tests when they protect meaningful behavior or a relevant
regression.

Do not add tests that merely mirror the implementation or repeat
coverage without a useful distinction.

## Use the configured environment

Use the project's established interpreter, SDK, JDK, Editor, wrappers,
dependencies, and runner.

Check relevant configuration before choosing commands. Do not install
a replacement framework, switch runners, or add reporting packages
merely to accommodate output filtering.

Preserve required flags, filters, settings, report formats, and fix
behavior. Distinguish checks that modify files from read-only checks
and keep any mutations within the authorized scope.

Before invoking a supported runner, read the relevant reference:

- Python checks: [Python](references/python.md).
- Maven or Gradle: [Maven and Gradle](references/maven-gradle.md).
- .NET checks: [.NET](references/dotnet.md).
- Unity Test Framework: [Unity](references/unity.md).

Read multiple references only when the project uses those workflows.
For other ecosystems, follow the project's established instructions.

## Preserve output-filter compatibility

When invoking Python checks, Maven, Gradle, .NET checks, or Unity tests:

- Use a standalone terminal tool call.
- Set the working directory through the tool.
- Run in the project's configured environment.
- Avoid shell chaining, pipes, redirection, and shell expansions.

These requirements allow the global check output filter to recognize
the command. Put necessary options directly in the runner invocation;
do not hide it inside a compound shell command.

Use the checks required by the project. Do not add or replace tools
solely to trigger filtering.

Inspect filtered summaries first. Read relevant sections of saved full
logs when needed to understand failures, warnings, missing execution,
or other uncertainty.

For workflows outside the filter's supported scope, including background training
and demos, use the established launcher and persistent-output mechanism. Do not
force those workflows through the filter or disable necessary output capture.

## Hand back long-running validation

Finish short focused checks and interpret their results. For model training,
lengthy Unity demos, benchmarks or other long-running validation, launch with the
established background runner and persistent logs/results. Confirm that the job
will survive the end of the tool call and chat turn; a session identifier alone
is not proof of that. Preserve run limits, failure stops, resource safeguards
and required review gates rather than relying on an agent watching the process.

Reuse existing diagnostics. Add targeted debug logging only where necessary to
answer the validation question; avoid per-frame or per-step log floods.

Perform a bounded startup check: confirm the intended configuration/run identity,
that useful output is being written, and that no immediate failure needs action.
Startup is not completion. Then end the turn, leaving the job running. Do not poll,
tail logs, sleep or wait until it completes unless the user explicitly requests
monitoring. If startup fails, diagnose that failure within scope; if the available
launcher cannot preserve the run, report the blocker rather than claim a launch.

Report the run identity, output paths, stopping conditions and pending validation.
Tell the user to prompt again when results are ready. Do not mark the task verified
or complete while necessary results remain pending. On the follow-up, inspect the
existing job and fresh result artifacts before considering any rerun. Do not
launch duplicate jobs or automatically restart failures. Interpret the final
outcome using the evidence rules below.

## Interpret the evidence

Check what actually executed and what the result establishes.

Distinguish:

- Newly executed checks.
- Reused results and their continued applicability.
- Cached, up-to-date, skipped, excluded, or undiscovered tests.
- Failures, interrupted runs, and missing prerequisites.
- Results that remain inconclusive.

A successful process exit does not prove that the intended tests ran.
An empty selection or missing report requires investigation.

When execution reports are relevant, inspect their location, freshness,
selected suites, and reported results. Do not treat an old report as
evidence of a new run.

Identify pre-existing failures when evidence supports that distinction;
do not assume every failure is unrelated to the task.

Do not weaken assertions, remove useful tests, or change requirements
merely to obtain a passing result.

## Complete the existing review and report

Before reporting completion, establish whether the evidence supports
the requested behavior and identify any remaining gaps.

Report proportionally:

- What was checked and the actual outcome.
- Important reused, cached, skipped, or missing execution.
- Relevant failures and unresolved limitations.
- What remains unverified and why.

Describe valid reused results explicitly as reused rather than newly
executed.

Preserve reports required by the project.
