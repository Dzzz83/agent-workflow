# Maven and Gradle checks

Prefer the project's existing `mvnw` or `gradlew` wrapper and configured
JDK. Preserve the established modules, tasks, profiles, test filters,
properties, and reporting behavior.

Run checks through a standalone terminal tool call with the working
directory set through the tool. Avoid shell chaining, pipes,
redirection, and shell expansions.

Do not clean, force reruns, or disable caches solely to produce fresh
reports. Use those operations when the task or evidence requires them.

Distinguish newly executed tests from cached, up-to-date, skipped,
excluded, or otherwise unexecuted tasks.

A successful build alone does not establish that tests ran. Check the
relevant execution summary and reports, including suite selection,
report location, and freshness.

Missing or unchanged reports do not establish new test execution.
They may reflect caching, skipped tasks, incorrect selection, or
another condition that needs clarification.

Keep Android device and emulator workflows unfiltered until their
filtering behavior has been separately validated.

Inspect filtered summaries first and read relevant sections of saved
full logs when needed.
