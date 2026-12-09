from pathlib import Path
import os
import signal
import subprocess
import sys
import time

import pytest

import hook
import jvm_adapter
from jvm_commands import project_roots
from jvm_reports import read_reports
from jvm_fixtures import maven, gradle, environment, build_command, write

RUNNER = Path(__file__).resolve().parents[1] / "runner.py"
XML = '<testsuite tests="1"><testcase classname="Probe" name="passing"/></testsuite>'


@pytest.mark.parametrize(
    "command",
    [
        "mvn test",
        "./mvnw clean verify",
        "mvn -B -f app/pom.xml -pl app -am test",
        "mvn -DskipTests=true package",
        "mvn failsafe:integration-test failsafe:verify",
        "gradle test",
        "./gradlew :app:testDebugUnitTest --no-daemon",
        "./gradlew -p project compileKotlin",
        "./gradlew test --tests Probe.passing",
        "gradle --console=plain test --build-cache",
    ],
)
def test_jvm_recognized(command):
    assert hook.check_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "mvn --version",
        "mvn clean",
        "mvn deploy",
        "mvn install",
        "mvn spring-boot:run",
        "mvn -Dmaven.surefire.debug test",
        "mvn -l output.log test",
        "mvn --unknown test",
        "./gradlew --continuous test",
        "gradle -t test",
        "gradle --dry-run test",
        "gradle connectedDebugAndroidTest",
        "gradle test connectedAndroidTest",
        "gradle pixel2DebugAndroidTest",
        "gradle wrapper",
        "gradle test --scan",
        "gradle test --include-build other",
        "gradle customTestTask",
        "./gradlew test | tail",
        "mvn test && echo done",
        "bash ./gradlew test",
    ],
)
def test_jvm_unsupported_unchanged(command):
    assert hook.check_command(command) is None


def test_project_paths_and_external_maven_module(tmp_path):
    write(
        tmp_path,
        "root/pom.xml",
        "<project><modules><module>../external</module></modules></project>",
    )
    roots = project_roots("maven", ["mvn", "-f", "root/pom.xml", "test"], tmp_path)
    assert roots == sorted([str(tmp_path / "root"), str(tmp_path / "external")])
    assert project_roots(
        "gradle", ["gradle", "--project-dir=root", "test"], tmp_path
    ) == [str(tmp_path / "root")]
    assert project_roots(
        "gradle", ["gradle", "-p", "ignored", "-p", "root", "test"], tmp_path
    ) == [str(tmp_path / "root")]


def test_snapshot_and_stale_reports(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    report = tmp_path / "app/target/surefire-reports/TEST-Probe.xml"
    write(tmp_path, str(report.relative_to(tmp_path)), XML)
    folder = tmp_path / "logs"
    folder.mkdir()
    argv, state = jvm_adapter.prepare("maven", ["mvn", "test"], folder)
    log = folder / "output.log"
    log.write_text("[INFO] Tests are skipped.\n[INFO] BUILD SUCCESS\n")
    summary = jvm_adapter.summarize("maven", state, log, 0, 1)
    assert argv == ["mvn", "test"]
    assert (
        "Ignored 1 unchanged" in summary
        and "no fresh test execution inferred" in summary
    )
    assert "Tests are skipped" in summary
    report.write_text(XML)
    summary = jvm_adapter.summarize("maven", state, log, 0, 1)
    assert "1 passed" in summary


def test_gradle_cached_status_and_missing_reports(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    _, state = jvm_adapter.prepare("gradle", ["gradle", "test"], folder)
    log = folder / "output.log"
    log.write_text(
        "> Task :app:test UP-TO-DATE\n> Task :library:test NO-SOURCE\n> Task :test FROM-CACHE\nBUILD SUCCESSFUL\n"
    )
    summary = jvm_adapter.summarize("gradle", state, log, 0, 1)
    assert "no fresh test execution inferred" in summary
    assert all(
        status in summary for status in ("UP-TO-DATE", "NO-SOURCE", "FROM-CACHE")
    )


def test_report_errors_skips_and_suite_output(tmp_path):
    report = tmp_path / "TEST-Probe.xml"
    report.write_text(
        '<testsuite tests="3"><testcase name="ok"><system-out>PASS_NOISE</system-out></testcase><testcase name="bad"><failure>ASSERT_DETAIL</failure><system-err>FAIL_STDERR</system-err></testcase><testcase name="skip"><skipped/></testcase><system-out>SUITE_DETAIL</system-out></testsuite>'
    )
    counts, details, notices = read_reports([str(report)])
    assert counts["passed"] == counts["failed/error"] == counts["skipped"] == 1
    assert "ASSERT_DETAIL" in str(details) and "FAIL_STDERR" in str(details)
    assert "SUITE_DETAIL" in str(details) and "PASS_NOISE" not in str(details)
    assert not notices
    report.write_text("<broken")
    counts, details, notices = read_reports([str(report)])
    assert counts["reports"] == 0 and notices


def test_report_limits_and_unknown_schema(tmp_path):
    report = tmp_path / "TEST-Probe.xml"
    report.write_text("<other/>")
    assert read_reports([str(report)])[2]
    with report.open("wb") as stream:
        stream.truncate(33 * 1024 * 1024)
    assert "exceeds" in str(read_reports([str(report)])[2])


def test_compiler_failure_without_reports(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    _, state = jvm_adapter.prepare("gradle", ["gradle", "test"], folder)
    log = folder / "output.log"
    log.write_text(
        "e: sample.kt:3: Unresolved reference\n"
        + "progress\n" * 10000
        + "FAILURE: Build failed\n* What went wrong:\nExecution failed for task ':compileKotlin'.\nCOMPILER_DETAIL\n* Try:\nBUILD FAILED\n"
    )
    summary = jvm_adapter.summarize("gradle", state, log, 1, 1)
    assert "Unresolved reference" in summary and "COMPILER_DETAIL" in summary
    assert len(summary) < 7000


def test_changed_report_with_zero_exit_still_shows_failures(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    _, state = jvm_adapter.prepare("maven", ["mvn", "test"], folder)
    write(
        tmp_path,
        "target/surefire-reports/TEST-Probe.xml",
        '<testsuite><testcase name="failure"><failure>IGNORED_TEST_FAILURE</failure></testcase></testsuite>',
    )
    log = folder / "output.log"
    log.write_text("[INFO] BUILD SUCCESS")
    result = jvm_adapter.summarize("maven", state, log, 0, 1)
    assert (
        "IGNORED_TEST_FAILURE" in result and "do not treat tests as passing" in result
    )


@pytest.fixture(params=["maven", "gradle"])
def real_project(request, tmp_path):
    configured = request.config.getoption("--jvm-tools-root")
    if not configured:
        pytest.skip("Use --jvm-tools-root to run actual JVM builds")
    tools = Path(configured)
    (maven if request.param == "maven" else gradle)(tmp_path, tools)
    return request.param, tmp_path, tools


def run_build(project, *args):
    tool, root, tools = project
    return subprocess.run(
        [sys.executable, str(RUNNER), "--", *build_command(tool, tools, *args)],
        cwd=root,
        env={**environment(tools), "TMPDIR": str(root)},
        text=True,
        capture_output=True,
        timeout=180,
    )


def test_real_multi_module_success_failure_and_compiler(real_project):
    tool, root, tools = real_project
    result = run_build(real_project, "verify" if tool == "maven" else "test")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "New/changed reports" in result.stdout and "passed" in result.stdout
    if tool == "maven":
        assert "4 passed" in result.stdout
    else:
        assert "3 passed" in result.stdout
    result = run_build(
        real_project,
        "-Dprobe.fail=true" if tool == "maven" else "-PprobeFail=true",
        "test",
    )
    assert result.returncode != 0 and "UNIT_PROBE_FAILURE" in result.stdout, (
        result.stdout
    )
    assert "FAILURE_BUILD_DETAIL" in result.stdout
    if tool == "maven":
        write(
            root,
            "app/src/main/java/Broken.java",
            "public class Broken { invalid syntax }\n",
        )
    else:
        write(
            root, "app/src/main/kotlin/Broken.kt", "fun broken() = missingProbeSymbol\n"
        )
    result = run_build(real_project, "test")
    assert result.returncode != 0
    assert (
        "COMPILATION" in result.stdout
        or "missingProbeSymbol" in result.stdout
        or "compiler" in result.stdout.lower()
    )
    assert "unchanged reports" in result.stdout


def test_real_skip_cached_and_dependency_failure(real_project):
    tool, root, tools = real_project
    result = run_build(real_project, "test")
    assert result.returncode == 0, result.stdout
    if tool == "maven":
        result = run_build(real_project, "-DskipTests=true", "test")
        assert "Tests are skipped" in result.stdout
        assert "no fresh test execution inferred" in result.stdout
        write(
            root,
            "app/src/test/java/IntegrationIT.java",
            'import org.junit.Test; public class IntegrationIT { @Test public void bad() { throw new AssertionError("INTEGRATION_PROBE_FAILURE"); } }',
        )
        result = run_build(real_project, "verify")
        assert result.returncode != 0 and "INTEGRATION_PROBE_FAILURE" in result.stdout
        pom = root / "app/pom.xml"
        pom.write_text(
            pom.read_text().replace(
                "</project>",
                "<dependencies><dependency><groupId>invalid.filter.fixture</groupId><artifactId>missing</artifactId><version>0</version></dependency></dependencies></project>",
            )
        )
        result = run_build(real_project, "--offline", "test")
    else:
        result = run_build(real_project, "test")
        assert (
            "UP-TO-DATE" in result.stdout
            and "no fresh test execution inferred" in result.stdout
        )
        result = run_build(real_project, ":app:testDebugUnitTest")
        assert result.returncode == 0 and "2 passed" in result.stdout
        result = run_build(real_project, "clean", "test", "--build-cache")
        assert result.returncode == 0, result.stdout
        result = run_build(real_project, "clean", "test", "--build-cache")
        assert result.returncode == 0 and "FROM-CACHE" in result.stdout
        assert "do not establish fresh test execution" in result.stdout
        with (root / "app/build.gradle").open("a") as stream:
            stream.write(
                "\ndependencies { implementation 'invalid.filter.fixture:missing:0' }\n"
            )
        result = run_build(real_project, "--offline", "test")
    assert result.returncode != 0
    assert (
        "invalid.filter.fixture" in result.stdout
        or "Could not resolve" in result.stdout
    )
    if tool == "maven":
        write(root, "pom.xml", "<broken")
    else:
        write(root, "build.gradle", "this is invalid { syntax\n")
    result = run_build(real_project, "--offline", "test")
    assert result.returncode != 0
    assert "pom.xml" in result.stdout or "build.gradle" in result.stdout


def test_large_failed_report_and_malformed_counts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "logs"
    folder.mkdir()
    _, state = jvm_adapter.prepare("maven", ["mvn", "test"], folder)
    write(
        tmp_path,
        "target/surefire-reports/TEST-Probe.xml",
        '<testsuite tests="1"><testcase name="bad"><failure>'
        + "x" * 50000
        + "</failure></testcase></testsuite>",
    )
    log = folder / "output.log"
    log.write_text("[ERROR] Failure\n[INFO] BUILD FAILURE\n")
    summary = jvm_adapter.summarize("maven", state, log, 1, 1)
    assert len(summary) < 7000 and "Output omitted" in summary
    report = tmp_path / "target/surefire-reports/TEST-Probe.xml"
    report.write_text('<testsuite tests="invalid"><testcase name="bad"/></testsuite>')
    counts, _, notices = read_reports([str(report)])
    assert not counts["passed"] and notices


def test_jvm_runs_once_and_preserves_arguments(tmp_path):
    wrapper = tmp_path / "mvnw"
    wrapper.write_text(
        f'#!{sys.executable}\nimport os,sys\nfrom pathlib import Path\np=Path("calls");p.write_text(p.read_text()+"x" if p.exists() else "x")\nprint("[WARNING]",repr(sys.argv[1:]),os.environ.get("PROBE_ENV"))\nsys.exit(7)\n'
    )
    wrapper.chmod(0o700)
    result = subprocess.run(
        [sys.executable, str(RUNNER), "--", "./mvnw", "-Dname=has spaces", "test"],
        cwd=tmp_path,
        env={**os.environ, "TMPDIR": str(tmp_path), "PROBE_ENV": "inherited"},
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 7
    assert "has spaces" in result.stdout and "inherited" in result.stdout
    assert (tmp_path / "calls").read_text() == "x"


def test_jvm_interruption_preserves_signal(tmp_path):
    wrapper = tmp_path / "gradlew"
    wrapper.write_text(
        f'#!{sys.executable}\nfrom pathlib import Path\nimport time\nPath("ready").touch()\ntime.sleep(30)\n'
    )
    wrapper.chmod(0o700)
    process = subprocess.Popen(
        [sys.executable, str(RUNNER), "--", "./gradlew", "test"],
        cwd=tmp_path,
        env={**os.environ, "TMPDIR": str(tmp_path)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        deadline = time.monotonic() + 10
        while not (tmp_path / "ready").exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        assert (tmp_path / "ready").exists()
        process.send_signal(signal.SIGTERM)
        stdout, _ = process.communicate(timeout=10)
        assert process.returncode == -signal.SIGTERM and "interrupted" in stdout
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
