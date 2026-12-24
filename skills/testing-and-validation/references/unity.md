# Unity Test Framework checks

Use the project's Unity Editor version and an explicit project path
for batch-mode Unity Test Framework checks.

Run checks through a standalone terminal tool call with the working
directory set through the tool. Avoid shell chaining, pipes,
redirection, and shell expansions.

Let the test runner control process completion. Avoid adding `-quit`. This does
not require the agent to watch it until completion: apply the skill's long-run
handback policy when appropriate and inspect final results on the user's follow-up.

Preserve required project flags, test platform, selections, result
paths, and other established invocation requirements.

Use an absolute, explicit Editor log path.

Check both the runner outcome and relevant test results. Establish
that the intended tests executed; do not infer success merely because
the Editor process launched or exited.

The filtered workflow supports Editor EditMode and PlayMode tests.

Keep these as separate workflows:

- Player or device tests.
- Normal Editor launches.
- Custom build methods.
- ROS/Unity integration runs.

Do not reshape those workflows merely to trigger the test filter.

Inspect filtered summaries first and read relevant sections of saved
full logs when needed.
