# Concise check output for Codex

A global `PreToolUse` hook rewrites supported direct check commands to use
a shared wrapper. Each command runs once. The wrapper saves combined stdout/stderr
and prints a summary, exit status, duration, and bounded diagnostics. Pytest and
unittest also produce structured results. No model call summarizes output.

## Supported commands

| Tool | Recognized forms | Filtering |
| --- | --- | --- |
| pytest | `pytest`, `py.test`, `python -m pytest` | JUnit results; unsuccessful cases and counts |
| unittest | `python -m unittest`, including `discover` | Standard buffered runner; unsuccessful cases and counts |
| Ruff | `ruff check`, `python -m ruff check` | Retain lint/configuration diagnostics; bound large output |
| mypy | `mypy`, `python -m mypy` | Retain type/configuration diagnostics; bound large output |
| Pyright | `pyright`, `python -m pyright` | Retain type/configuration diagnostics; bound large output |
| Maven | `mvn`, `./mvnw` with supported compile/test/package/verify phases | Fresh Surefire/Failsafe XML results plus build diagnostics |
| Gradle | `gradle`, `./gradlew` with JVM test/build/compile tasks | Fresh JUnit XML results plus build/task diagnostics |
| .NET tests | `dotnet test` | Fresh TRX results when available; bounded console fallback |
| .NET build | `dotnet build` | Compiler warnings/errors, build status, bounded console output |
| Unity tests | Direct `Unity -batchmode -runTests -projectPath ...` | Fresh NUnit XML for Editor EditMode/PlayMode; Editor diagnostics |

Python version suffixes and explicit virtual-environment paths are supported.
Supported checks can also run through `distrobox enter NAME -- COMMAND ...` or
`distrobox-enter NAME -- COMMAND ...`. The matcher accepts an explicit container
name (positional or `--name`/`-n`), an explicit command separator (`--`, `-e`, or
`--exec`), and `--no-tty`/`-T`, `--clean-path`, and `--no-workdir`/`-nw` options.
It preserves the container prefix and runs the wrapper inside the container using
`/usr/bin/python3`; the original check still uses its selected interpreter and
environment. The installed scripts must be visible at the same absolute path in
the container, as with a standard shared-home Distrobox. Custom-home containers
without that shared path are unsupported. Rootful entry, additional container
manager flags, and shell launchers such as `bash -lc` pass through unchanged.
Keep required ROS environment setup in the project's configured environment;
the hook does not source ROS setup files or rewrite shell setup commands.

Syntax checks (`py_compile`, `compileall`) are left unchanged because their output
is already concise. The hook does not install tools or decide which checks to run.
Use the checks and environment required by the project. Prefer each JVM project's
existing Maven or Gradle wrapper and configured JDK. The adapter does not alter
build arguments, selected tasks, compiler settings, or dependency repositories.

Shell operators, expansions, environment assignments, custom scripts, `uv run`,
tox, help/version commands, MCP test tools, and unfamiliar commands pass through.
Explicit machine-readable/report-output options, watch modes, stub installation
or generation, Ruff fix/diff/format flags, and unittest's catch-interrupt mode also
pass through. Lint/type-check arguments and requested diagnostic content are not
rewritten. Ruff fixes enabled in project configuration retain the tool's original
behavior; this hook does not override project settings.

For .NET, `dotnet test` and `dotnet build` keep **all original arguments**. The
filter does not select VSTest/Microsoft.Testing.Platform (MTP), add packages, change
frameworks, or inject runner-specific flags. For an established VSTest project,
`dotnet test --logger trx` supplies structured results. For an established native
MTP project with a TRX reporting extension already registered, use the project's
supported `--report-trx` invocation. Older MTP/VSTest integration can require
`dotnet test -- --report-trx`; inspect the project first. Do not add reporting
dependencies merely to enable filtering. Plain `dotnet test` is still filtered,
but without readable reports its fallback is a bounded console excerpt, which can
include successful-test output. Discovery/help, interactive/debug/diagnostic and
binary-log invocations pass through. `dotnet run`, watch, publish, direct MSBuild,
custom launchers, and IDE test tools are outside this adapter.

Unity interception requires a direct Editor executable, `-batchmode`, `-runTests`,
and an explicit `-projectPath`. Only Editor EditMode/default and PlayMode are
included. Player/device targets, `-executeMethod`, license-management operations,
legacy result flags, and invocations with `-quit` pass through. Let the test runner
finish and exit; the filter does not remove existing flags. When absent, it adds
an absolute unique `-testResults` path and `-logFile -` so Editor output reaches
the saved full log. Explicit result paths are preserved; relative XML paths are
resolved under the Unity project. An explicit Editor log must be absolute (or
`-`) to qualify for filtering. A fresh explicit log is excerpted separately and
its path is shown; it remains user-owned and is not copied/deleted by the filter.
Normal Editor launches, builds, ROS/Unity smoke tests, and game behavior outside
the Test Framework are not intercepted.

For pytest, existing JUnit options, collection-only, debugging, and disabled capture
(`-s`, `--capture=no`) bypass filtering. It adds JUnit reporting options for supported
commands. The original pytest output-capture exclusions remain unchanged.

Unittest runs through a stdlib `TextTestRunner` subclass with buffering enabled,
equivalent to `-b`. Explicit `-b`/`--buffer` options, including combined short
options and discovery flags, are accepted by the standard unittest CLI parser.
Successful tests' Python stdout/stderr are discarded by unittest;
failing output is included in its diagnostics. The full log retains what the runner
emits, not the successful output that unittest's own buffer discarded. This standard
buffering can affect tests that depend on real stdout objects. Use an unfiltered
project runner when raw output or debugging is required. Custom unittest runners
invoked as Python scripts are not intercepted.

Maven supports `test`, `verify`, `package`, `compile`, `test-compile`, and the short
Surefire/Failsafe goals, optionally preceded by `clean`. Gradle supports common
JVM tasks such as `test`, `check`, `build`, `integrationTest`, `jvmTest`, compilation,
and Android local-task names such as `:app:testDebugUnitTest`. Separated `-f`/`--file`
and `-p`/`--project-dir` paths are recognized. Unknown flags/tasks, deployment/install
phases, debug/wait modes, continuous builds, scans, and device/emulator tasks pass
through. These checks preserve the original build's side effects and exit policy;
a zero exit is not assumed to mean tests passed when reports show failures.

The Android-style task was verified using a JVM `Test` fixture, not an Android
Gradle plugin build. Real Android local-unit-test compatibility, instrumentation,
managed devices, and emulator behavior have not been verified. Windows `.cmd` and
`.bat` launchers are not recognized by this POSIX implementation.

Working directory, executable/environment, stdin, and exit status are
preserved. Stdout/stderr share a non-interactive log stream; terminal color/progress
rendering can differ. No PATH shim or global test-framework setting is installed.

## Output and failures

Successful test runs produce compact summaries. Failed test results keep assertions,
tracebacks, and captured failure output. Unittest additionally reports skips,
expected failures, unexpected successes, subtest/fixture errors, and empty suites.
Missing or malformed reports show diagnostics and never imply success.

Lint/type-check output is already actionable: it is retained rather than reduced to
"pass/fail". Empty output is described only as "completed without output"; the exit
status is always shown. Warnings are retained even when the tool exits zero.
Diagnostic detail is limited to 6,500 characters. Oversized output uses a head/tail
excerpt, an explicit omission notice, and the full log path. Early and late errors
remain available; the complete log can be read in focused sections when needed.

Pytest XML counts group skips/expected failures; the terminal summary carries more
precise outcome counts. There are no claimed passed counts inferred from empty or
invalid reports.

JVM adapters snapshot standard reports before and after the build. Unchanged
reports are ignored. Maven searches `target/surefire-reports/TEST-*.xml` and
`target/failsafe-reports/TEST-*.xml`, including modules. Gradle searches each module's
`build/test-results/<task>/TEST-*.xml`. Explicit project paths and static Maven module
paths are handled. Custom build/report directories, dynamic external modules, or
concurrent builds may prevent complete attribution; console output remains the
fallback. Search/size limits and malformed reports are reported explicitly.

Counts describe new/changed reports, not proof that every task executed. Gradle
`UP-TO-DATE`, `FROM-CACHE`, `NO-SOURCE`, skipped tasks, and Maven test-skipping messages
are retained. Cached-task counts are explicitly distinguished from fresh execution.
Build/compiler/dependency/configuration failures retain console excerpts even when
some XML reports exist. Failing suite-level stdout/stderr may include output from
other tests when the report does not attribute it to individual cases.

.NET discovers `.trx` files beneath `TestResults` in the working/project tree,
plus explicit `--results-directory` locations. It preserves failed-case output,
stack traces, skips, inconclusive/unknown outcomes, and run-level errors. Aggregate
TRX successful-test stdout is omitted. Unity reads only the selected result XML
and retains case and suite/setup failures. Both adapters snapshot before running;
missing, unchanged, malformed, oversized, and empty reports never establish test
success. New/changed report counts describe report entries, not proof of fresh
execution for every target. Concurrent processes, copied reports, dynamic external
projects, and custom output paths can prevent complete attribution. MTP `merged`
TRX directories are explicitly excluded to avoid counting raw and merged reports
twice; merged-only output uses the console fallback. Retries are reported as the
underlying report records them, not reconstructed into unique logical tests.

The original command's exit status is retained, including unsuccessful runs and
signal termination. A forced kill of the wrapper cannot produce a final summary;
the execution tool must report its timeout or termination instead.

## Logs

Logs live in the system temporary directory under `codex-pytest-output-<uid>/`,
inside a directory restricted to the current user (0700). Logs may include anything
the tests print. Completed runs older than seven days or beyond the newest 30 are
removed on the next run. Active/incomplete runs are left alone. OS temporary-file
cleanup may remove logs sooner. Individual log files have no size cap so the
complete output is preserved; the number/age retention is not a disk-byte quota.
For Distrobox runs these paths are inside the selected container. Read a saved
log through that container, for example `distrobox enter ros-noetic -- cat
/tmp/codex-pytest-output-1000/run-EXAMPLE/output.log`; the host's `/tmp` may differ.

## Installation

Run `python3 install.py` from this directory. It copies scripts to a versioned,
content-addressed directory under `~/.codex/hooks/` and adds a `^Bash$` hook to
`~/.codex/hooks.json`. Existing hooks are preserved, with a backup if that file
already existed. Updates replace only this filter's previous handler in place,
preserving the positions and contents of unrelated hooks. The regular `config.toml`
settings are untouched by the installer. Codex's hook review UI saves the exact
trusted hash in `config.toml`.

Review/trust the exact hook definition through Codex's `/hooks` interface before
using it. Restart the desktop app or start a fresh chat if the current session
does not reload hooks. Discovery/trust can be inspected without running a model:

```bash
python3 runtime_status.py /usr/lib/chatgpt/resources/codex "$PWD"
```

To disable it, disable this hook in `/hooks`, or remove only the matcher group
whose command points to `pytest-output-filter-.../hook.py` in `~/.codex/hooks.json`.
Keep other hooks intact. Then restart/reload Codex. Installed version directories
can be deleted after their hook entries are removed.

## Verification

```bash
python3 -m pytest -q tests
# Exercise the Distrobox wrapper in an existing shared-home container:
python3 -m pytest -q tests/test_distrobox.py --distrobox-container=ros-noetic
# Include real optional-tool checks from an isolated environment:
python3 -m pytest -q tests --check-tools-bin=/path/to/venv/bin
# Also exercise disposable real Maven/Gradle sample builds:
python3 -m pytest -q tests --check-tools-bin=/path/to/venv/bin --jvm-tools-root=/path/to/test-tools
# Real xUnit, NUnit, MSTest/VSTest, and native MTP checks (.NET 10 fixture):
python3 -m pytest -q tests/test_csharp.py --dotnet-tools-root=/tmp/disposable-dotnet-cache
# Optional actual Unity Editor checks with installed read-only package sources:
python3 -m pytest -q tests/test_csharp.py -k real_unity --unity-editor=/path/to/Editor/Unity --unity-package-cache=/path/to/Library/PackageCache
```

Tests exercise actual pytest/unittest processes, optional real Ruff/mypy/Pyright
executables, command recognition, diagnostics, output bounds, abnormal exits,
interruption, log retention, and installation. Real optional-tool checks are skipped
unless those tools are on PATH or provided with `--check-tools-bin`. JVM build
tests require `--jvm-tools-root`, containing `apache-maven-3.9.11` and `gradle-9.1.0`,
and a compatible JDK selected with `JVM_TEST_JAVA_HOME` (or `JAVA_HOME`/discovery).
They generate disposable multi-module Maven and Java/Kotlin Gradle projects.
The fixture launchers choose these distributions; production projects keep their
own wrappers and version choices. No Java projects on this machine were modified.
Unit tests of the hook JSON contract do not by themselves prove desktop interception;
that requires a live runtime smoke test.

Distrobox regression tests compare direct and rewritten unittest commands with no
buffer flag, `-b`, and `--buffer`, including passing/failing cases, captured output,
counts, saved logs/results, and exit status. Without `--distrobox-container` those
real container tests are skipped; launcher fixtures alone do not establish
container compatibility. The real container fixtures are created beneath the
source folder, which must be shared with the container, and removed afterward.
The unittest path was verified with Python 3.8 in the existing `ros-noetic`
container; other tools inside Distrobox require their own environment checks.

C# tests cover failing/passing/skipped cases, zero matching tests, compiler errors,
missing/stale/malformed reports, aggregate stdout, bounded diagnostics, and exact
command/environment/exit preservation. Real .NET fixtures need network access on
first restore and place NuGet packages and CLI state under the supplied temporary
directory. Actual Editor fixtures require installed Unity Test Framework and NUnit
packages and a usable license; no license activation is performed. EditMode and
Editor PlayMode passing/failing runs and compiler failures were verified with
Unity 6000.6.0f1/Test Framework 1.8.0 on Linux. Other Unity versions, built-player/
device tests, Windows launchers, Mono/MSBuild, and IDE integrations are unverified.
The Unity fixture is separate from the user's application.

`python3 tests/runtime_smoke.py` performs that live check with a local deterministic
API stub and the installed desktop Codex binary. It calls no language model or
external API, and verifies actual tool results, including passing and failing runs.
Supply `--tools-bin /path/to/venv/bin` to test all adapters, and optionally
`--workspace /path/to/workspace` to create disposable fixtures within a workspace.
Add `--jvm-tools-root /path/to/test-tools` for actual Maven and Gradle tool calls.
Gradle requires local coordination sockets even with `--offline`. The disposable
JVM runtime smoke test enables networking only for its own workspace sandbox; it
does not change global security settings. Normal Gradle runs may require the same
permission from your execution environment. Use `--only-kind gradle` to repeat only
those runtime checks.
Add `--dotnet-tools-root /tmp/disposable-dotnet-cache` for real .NET tool calls;
its package cache must be populated and requires a .NET SDK. `--only-kind
dotnet-test` or `--only-kind dotnet-build` limits those checks. Like Gradle, VSTest
needs local sockets, so this disposable test enables networking only in its own
sandbox; global security settings remain unchanged. The conservative shell matcher
also bypasses literal `~`, even when quoted; use an exact-name filter when suitable
or accept unfiltered output for the project's required expression. Unity verification
uses actual direct Editor runs plus hook matching tests; it does not imply that
IDE or Unity MCP tool output is intercepted.
On another Linux/POSIX machine, copy this source folder, run `python3 install.py`,
then review/trust the new hook definition locally; absolute install paths and trust
are machine-specific. A working `/usr/bin/python3` is required by this installer.
User-entered `!` shell commands bypass this interception; the hook targets agent
tool calls. Already-running chats may require a desktop restart before using it.
