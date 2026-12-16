# .NET checks

Preserve the project's configured SDK, test platform, settings, filters,
and reporting dependencies.

Determine whether the project uses VSTest, Microsoft.Testing.Platform
(MTP), or another established workflow before choosing reporting flags.

Run checks through a standalone terminal tool call with the working
directory set through the tool. Avoid shell chaining, pipes,
redirection, and shell expansions.

Use `--logger trx` only with an established VSTest workflow.

For MTP, use the project's supported `--report-trx` invocation when an
MTP TRX extension is already installed.

Do not add reporting packages or switch runners solely to support
output filtering.

Check whether the intended tests actually executed. Distinguish build
success from test execution, and account for filters, skipped tests,
empty selections, and interrupted runs.

Missing or unchanged reports do not establish new test execution.
Inspect relevant reports and their freshness when reports are needed
to interpret the result.

Inspect filtered summaries first and read relevant sections of saved
full logs when needed.
