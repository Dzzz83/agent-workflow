---
name: project-verification
description: Select, run, and interpret focused project checks using the project's established environment and verification tools. Use when preparing or performing tests, builds, linting, static analysis, or other project validation during implementation, debugging, refactoring, or requested verification.
---

# Project Verification

Establish whether the changed behavior works using checks appropriate
to the change. Preserve the project's environment, runner, and reporting
requirements, and distinguish successful execution from incomplete or
inconclusive evidence.

Integrate this workflow into the current task's verification. Do not
add a separate verification phase or self-review cycle when the task
already includes them.

## Establish what needs verification

Read applicable project instructions and identify the behavior affected
by the task.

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

Keep the scope proportional. Do not run unrelated suites or introduce
new tools merely to make verification appear comprehensive.

When describing a plan rather than executing work, identify proposed
checks without presenting them as completed.

## Reuse valid evidence

Reuse existing tests where practical. Add or update tests when they
protect meaningful behavior or a relevant regression.

Do not add tests that merely mirror the implementation or repeat
coverage without a useful distinction.

Reuse previous results only while the relevant code, dependencies,
configuration, environment, and test conditions remain unchanged.

After a further edit, rerun checks whose conclusions the edit could
invalidate. Reuse unaffected results.

Broaden verification when failures, dependencies, or new evidence
justify it rather than repeating checks routinely.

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

For workflows outside the filter's supported scope, use the established
unfiltered workflow and assess its actual output.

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

For failures, inspect the relevant output before assigning a cause.
Separate confirmed findings from hypotheses. Identify pre-existing
failures when evidence supports that distinction; do not assume every
failure is unrelated to the task.

Do not weaken assertions, remove useful tests, or change requirements
merely to obtain a passing result.

## Complete the existing review and report

Use the task's existing focused self-review. If it produces fixes,
inspect them and rerun only the checks those fixes invalidate.

Before reporting completion, establish whether the evidence supports
the requested behavior and identify any remaining gaps.

Report proportionally:

- What was checked and the actual outcome.
- Important reused, cached, skipped, or missing execution.
- Relevant failures and unresolved limitations.
- What remains unverified and why.

Do not claim a check passed unless it ran successfully. Describe valid
reused results explicitly as reused rather than newly executed.

If a necessary check cannot run, state the missing prerequisite and
the behavior that remains unverified.

Remove disposable verification artifacts created for the task once
they are no longer needed. Preserve user files, reusable regression
tests, and reports required by the project.
