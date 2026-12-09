# Python checks

Use the project's configured Python environment and established
commands. Check project configuration and documented scripts before
choosing between pytest, unittest, or another runner.

Run checks through a standalone terminal tool call with the working
directory set through the tool. Avoid shell chaining, pipes,
redirection, and shell expansions.

Prefer normal pytest capture and unittest buffering (`-b`).

Use capture-disabled or interactive commands only when the task
requires them.

The unittest output filter enables standard buffering. If buffering
affects test behavior, use an established unfiltered project runner
and inspect its output.

Preserve required test selections, plugins, settings, and report
formats. Do not switch runners or add dependencies to trigger filtering.

Check that the intended tests were collected and executed. Distinguish
passing tests from skipped tests, deselected tests, empty collection,
and collection errors.

Inspect the filtered summary first, then relevant sections of saved
full logs when needed.
