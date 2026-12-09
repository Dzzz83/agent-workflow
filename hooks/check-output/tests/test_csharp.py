import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

import csharp_adapter as adapter
from csharp_reports import read_report, snapshot
import hook
from csharp_fixtures import dotnet, environment, unity, write

RUNNER = Path(__file__).resolve().parents[1] / "runner.py"
TRX = """<TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010"><Results>
<UnitTestResult testName="passing" outcome="Passed"><Output><StdOut>SUCCESS_CAPTURE_NOISE</StdOut></Output></UnitTestResult>
<UnitTestResult testName="bad" outcome="Failed"><Output><ErrorInfo><Message>ASSERT_DETAIL</Message><StackTrace>STACK_DETAIL</StackTrace></ErrorInfo><StdOut>FAIL_CAPTURE</StdOut></Output></UnitTestResult>
<UnitTestResult testName="skip" outcome="NotExecuted"/></Results><ResultSummary outcome="Failed"><Counters total="3" failed="1"/></ResultSummary></TestRun>"""
UNITY = """<test-run total="3" failed="1"><test-suite result="Failed"><test-case fullname="passing" result="Passed"><output>SUCCESS_CAPTURE_NOISE</output></test-case><test-case fullname="bad" result="Failed"><failure><message>ASSERT_DETAIL</message><stack-trace>STACK_DETAIL</stack-trace></failure><output>FAIL_CAPTURE</output></test-case><test-case fullname="skip" result="Skipped"><reason><message>intentional skip</message></reason></test-case></test-suite></test-run>"""


@pytest.mark.parametrize(
    "command",
    [
        "dotnet test",
        "dotnet build app.csproj --no-restore",
        "dotnet test --logger trx",
        "dotnet test --project Probe.csproj --report-trx",
        "dotnet test -- --report-trx",
        "Unity -batchmode -runTests -projectPath /tmp/project",
        "/opt/Unity -batchmode -runTests -projectPath /tmp/project -testPlatform PlayMode",
    ],
)
def test_commands_recognized(command):
    assert hook.check_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "dotnet test --help",
        "dotnet test --list-tests",
        "dotnet test --diag debug.txt",
        "dotnet watch test",
        "dotnet run",
        "dotnet build -bl",
        "dotnet publish",
        "Unity -batchmode -projectPath /tmp/project -quit",
        "Unity -batchmode -runTests -projectPath /tmp/project -quit",
        "Unity -batchmode -runTests -projectPath /tmp/project -testPlatform Android",
        "Unity -batchmode -runTests -projectPath /tmp/project -executeMethod Foo.Bar",
        "Unity -runTests -projectPath /tmp/project",
        "dotnet test && echo done",
    ],
)
def test_special_commands_bypass(command):
    assert hook.check_command(command) is None


@pytest.mark.parametrize("unity,xml", [(False, TRX), (True, UNITY)])
def test_failures_captures_and_skips(tmp_path, unity, xml):
    report = tmp_path / "report.xml"
    report.write_text(xml)
    counts, details, notices = read_report(report, unity)
    assert counts == {"passed": 1, "failed/error": 1, "skipped": 1}
    assert all(s in details for s in ["ASSERT_DETAIL", "STACK_DETAIL", "FAIL_CAPTURE"])
    assert "SUCCESS_CAPTURE_NOISE" not in details and not notices


def test_suite_and_run_failures_without_cases(tmp_path):
    report = tmp_path / "report.xml"
    report.write_text(
        '<test-run total="0" failed="1"><test-suite result="Failed"><failure><message>SETUP_FAILURE</message></failure></test-suite></test-run>'
    )
    counts, details, notices = read_report(report, True)
    assert counts["run/suite failures"] == 1 and "SETUP_FAILURE" in details and notices
    report.write_text(
        '<TestRun><ResultSummary outcome="Aborted"><Output><ErrorInfo><Message>HOST_CRASH</Message></ErrorInfo></Output></ResultSummary></TestRun>'
    )
    _, details, notices = read_report(report)
    assert "HOST_CRASH" in details and "Aborted" in details and notices


def test_aggregate_passing_stdout_omitted(tmp_path):
    report = tmp_path / "report.trx"
    report.write_text(
        TRX.replace(
            '<Counters total="3" failed="1"/>',
            '<Counters total="3" failed="1"/><Output><StdOut>AGGREGATE_PASSING_NOISE</StdOut><ErrorInfo><Message>RUN_ERROR_DETAIL</Message></ErrorInfo></Output>',
        )
    )
    _, details, _ = read_report(report)
    assert "AGGREGATE_PASSING_NOISE" not in details and "RUN_ERROR_DETAIL" in details


def test_unity_relative_xml_and_unsupported_logs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    argv = [
        "Unity",
        "-batchmode",
        "-runTests",
        "-projectPath",
        "project",
        "-testResults",
        "custom.xml",
    ]
    _, report = adapter.prepare("unity-test", argv, tmp_path)
    assert json.loads(report.read_text())["files"] == [
        str(tmp_path / "project/custom.xml")
    ]
    assert (
        hook.check_command(
            "Unity -batchmode -runTests -projectPath project -logFile relative.log"
        )
        is None
    )
    assert (
        hook.check_command(
            "Unity -batchmode -runTests -projectPath project -testResults"
        )
        is None
    )


def test_merged_trx_not_double_counted(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    _, report = adapter.prepare("dotnet-test", ["dotnet", "test"], folder)
    write(tmp_path, "TestResults/raw.trx", TRX)
    write(tmp_path, "TestResults/merged/merged.trx", TRX)
    log = folder / "output.log"
    log.write_text("Failed! 1\n")
    summary = adapter.summarize("dotnet-test", report, log, 1, 1)
    assert "1 failed/error" in summary and "(1 reports)" in summary
    assert "Merged TRX excluded" in summary


def test_preserve_dotnet_flags_and_unity_paths(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    argv = ["dotnet", "test", "--", "--report-trx", "--results-directory", "custom"]
    prepared, report = adapter.prepare("dotnet-test", argv, tmp_path)
    assert prepared == argv
    assert json.loads(report.read_text())["dirs"] == [str(tmp_path / "custom")]
    argv = ["Unity", "-batchmode", "-runTests", "-projectPath", "project"]
    prepared, report = adapter.prepare("unity-test", argv, tmp_path)
    assert prepared[: len(argv)] == argv and prepared[-2:] == ["-logFile", "-"]
    assert prepared[len(argv) : len(argv) + 2] == [
        "-testResults",
        str(tmp_path / "results.xml"),
    ]
    explicit = argv + ["-testResults", "custom.xml", "-logFile", "editor.log"]
    prepared, report = adapter.prepare("unity-test", explicit, tmp_path)
    assert prepared == explicit


def test_stale_fresh_malformed_and_external_reports(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    write(tmp_path, "external/previous.trx", TRX)
    _, state = adapter.prepare(
        "dotnet-test", ["dotnet", "test", "--results-directory", "external"], folder
    )
    log = folder / "output.log"
    log.write_text("Build succeeded.\nNo test matches the given testcase filter.\n")
    summary = adapter.summarize("dotnet-test", state, log, 0, 1)
    assert "Ignored 1 unchanged" in summary and "No test matches" in summary
    write(tmp_path, "external/previous.trx", TRX)
    summary = adapter.summarize("dotnet-test", state, log, 0, 1)
    assert "1 failed/error" in summary and "do not treat tests as passing" in summary
    write(tmp_path, "external/previous.trx", "<broken")
    assert "Cannot read" in adapter.summarize("dotnet-test", state, log, 1, 1)


def test_parser_security_size_and_discovery_symlinks(tmp_path):
    report = tmp_path / "report.trx"
    report.write_text('<!DOCTYPE TestRun [<!ENTITY a "x">]><TestRun/>')
    with pytest.raises(ValueError, match="DTD"):
        read_report(report)
    with report.open("wb") as stream:
        stream.truncate(33 * 1024 * 1024)
    with pytest.raises(ValueError, match="exceeds"):
        read_report(report)
    write(tmp_path, "TestResults/real.trx", TRX)
    (tmp_path / "TestResults/link.trx").symlink_to(report)
    found, _ = snapshot([str(tmp_path)])
    assert len(found) == 1


def test_compiler_early_errors_bounded_and_editor_log(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _, state = adapter.prepare(
        "unity-test",
        ["Unity", "-logFile", "editor.log", "-testResults", "out.xml"],
        tmp_path,
    )
    log = tmp_path / "output.log"
    log.write_text("error CS1002: COMPILER_DETAIL\n" + "noise\n" * 20000)
    write(
        tmp_path,
        "editor.log",
        "start\n"
        + "noise\n" * 5000
        + "error CS1002: LICENSE_FAILURE_DETAIL\n"
        + "noise\n" * 5000,
    )
    summary = adapter.summarize("unity-test", state, log, 1, 1)
    assert "COMPILER_DETAIL" in summary and "LICENSE_FAILURE_DETAIL" in summary
    assert "no test success inferred" in summary and len(summary) < 7500


def test_dotnet_runs_once_and_preserves_environment(tmp_path):
    executable = tmp_path / "dotnet"
    executable.write_text(
        f'#!{sys.executable}\nimport os,sys\nfrom pathlib import Path\np=Path("calls");p.write_text(p.read_text()+"x" if p.exists() else "x")\nprint("error:",repr(sys.argv[1:]),os.environ.get("PROBE_ENV"))\nsys.exit(8)\n'
    )
    executable.chmod(0o700)
    result = subprocess.run(
        [
            sys.executable,
            str(RUNNER),
            "--",
            str(executable),
            "test",
            "--filter",
            "Name has spaces",
        ],
        cwd=tmp_path,
        env={**os.environ, "TMPDIR": str(tmp_path), "PROBE_ENV": "inherited"},
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert (
        result.returncode == 8
        and "inherited" in result.stdout
        and "Name has spaces" in result.stdout
    )
    assert (tmp_path / "calls").read_text() == "x"


@pytest.mark.parametrize("framework", ["xunit", "nunit", "mstest", "mtp"])
def test_real_dotnet_frameworks(request, tmp_path, framework):
    configured = request.config.getoption("--dotnet-tools-root")
    if not configured:
        pytest.skip("Use --dotnet-tools-root for real .NET restore/build/test checks")
    if not shutil.which("dotnet"):
        pytest.fail(".NET SDK required")
    tools = Path(configured)
    dotnet(tmp_path, framework)
    env = {**environment(tools), "TMPDIR": str(tmp_path)}
    flags = ["--report-trx"] if framework == "mtp" else ["--logger", "trx"]

    def run(*args, fail=False):
        return subprocess.run(
            [sys.executable, str(RUNNER), "--", "dotnet", *args],
            cwd=tmp_path,
            env={**env, "CSHARP_FAIL": "1" if fail else "0"},
            text=True,
            capture_output=True,
            timeout=180,
        )

    result = run("test", *flags)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "2 passed" in result.stdout and "1 skipped" in result.stdout, result.stdout
    assert "SUCCESS_CAPTURE_NOISE" not in result.stdout
    result = run("test", *flags, fail=True)
    assert result.returncode != 0 and "CSHARP_FAILURE_DETAIL" in result.stdout, (
        result.stdout
    )
    assert "SUCCESS_CAPTURE_NOISE" not in result.stdout
    # No matching tests must not reuse the previous report as new passing evidence.
    if framework != "mtp":
        result = run("test", "--no-build", "--filter", "FullyQualifiedName~NoSuchTest")
        assert "no test success inferred from reports" in result.stdout
    write(tmp_path, "Broken.cs", "class Broken { invalid syntax }\n")
    result = run("build", "--no-restore")
    assert result.returncode != 0 and "error CS" in result.stdout, result.stdout


def test_real_unity_edit_play_compiler(request, tmp_path):
    editor = request.config.getoption("--unity-editor")
    cache = request.config.getoption("--unity-package-cache")
    if not editor or not cache:
        pytest.skip(
            "Use --unity-editor and --unity-package-cache for actual Editor checks"
        )
    project = tmp_path / "project"
    unity(project, cache)

    def run(platform, fail=False, *extra):
        return subprocess.run(
            [
                sys.executable,
                str(RUNNER),
                "--",
                editor,
                "-batchmode",
                "-nographics",
                "-runTests",
                "-projectPath",
                str(project),
                "-testPlatform",
                platform,
                "-forgetProjectPath",
                *extra,
            ],
            cwd=tmp_path,
            env={
                **os.environ,
                "TMPDIR": str(tmp_path),
                "CSHARP_FAIL": "1" if fail else "0",
            },
            capture_output=True,
            text=True,
            timeout=180,
        )

    for platform, fail in [
        ("EditMode", False),
        ("EditMode", True),
        ("PlayMode", False),
        ("PlayMode", True),
    ]:
        result = run(platform, fail)
        if fail:
            assert result.returncode != 0 and "UNITY_FAILURE_DETAIL" in result.stdout, (
                result.stdout
            )
        else:
            assert (
                result.returncode == 0
                and "2 passed" in result.stdout
                and "1 skipped" in result.stdout
            ), result.stdout
        assert "SUCCESS_CAPTURE_NOISE" not in result.stdout
    write(project, "Assets/EditMode/Broken.cs", "class Broken { invalid syntax }\n")
    result = run("EditMode", False, "-logFile", str(tmp_path / "explicit-editor.log"))
    assert result.returncode != 0 and "error CS" in result.stdout, result.stdout
    assert "no test success inferred from reports" in result.stdout
