import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

import pytest

from adapters import command_kind
import hook
from output import log_excerpt
from unittest_adapter import summarize

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "command,kind",
    [
        ("python -m unittest discover -v", "unittest"),
        (".venv/bin/python3 -m unittest -b test_a", "unittest"),
        ("ruff check .", "ruff"),
        ("python -m ruff check sample.py", "ruff"),
        (".venv/bin/mypy --strict sample.py", "mypy"),
        ("python3 -m mypy sample.py", "mypy"),
        ("pyright sample.py", "pyright"),
        ("python3 -m pyright sample.py", "pyright"),
    ],
)
def test_check_recognition(command, kind):
    assert command_kind(hook.check_command(command)) == kind
    event = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command},
    }
    assert (
        "runner.py"
        in hook.handle(event)["hookSpecificOutput"]["updatedInput"]["command"]
    )


@pytest.mark.parametrize(
    "command",
    [
        "python -m py_compile a.py",
        "python -m compileall .",
        "python -m unittest --help",
        "python -m unittest -c",
        "python -m unittest -vc",
        "ruff format .",
        "ruff check --fix .",
        "ruff check --fix-only .",
        "ruff check --unsafe-fixes .",
        "ruff check --diff .",
        "ruff check --watch .",
        "ruff check -wq .",
        "ruff check --output-format=json .",
        "ruff check -o report.txt .",
        "ruff check -oreport.txt .",
        "ruff check --statistics .",
        "ruff check --show-settings .",
        "ruff check --add-noqa .",
        "mypy --output=json a.py",
        "mypy -Ojson a.py",
        "mypy --install-types a.py",
        "mypy --html-report out a.py",
        "pyright --outputjson a.py",
        "pyright --watch",
        "pyright --createstub package",
        "pyright --verifytypes package",
        "ruff check . | tail",
        "mypy a.py && pyright a.py",
        "pyright '*.py'",
        "python test_custom.py",
    ],
)
def test_unsupported_checks_pass_through(command):
    assert hook.check_command(command) is None


def execute(tmp_path, argv):
    return subprocess.run(
        [sys.executable, str(ROOT / "runner.py"), "--", *argv],
        cwd=tmp_path,
        env={**os.environ, "TMPDIR": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=30,
    )


def log_path(result):
    return Path(
        next(
            line.removeprefix("Full log: ")
            for line in result.stdout.splitlines()
            if line.startswith("Full log: ")
        )
    )


def unittest_case(tmp_path, source, *args):
    (tmp_path / "test_example.py").write_text("import unittest\n" + source)
    return execute(tmp_path, [sys.executable, "-m", "unittest", *args])


def test_unittest_success_noise_and_run_once(tmp_path):
    result = unittest_case(
        tmp_path,
        "from pathlib import Path\nclass Checks(unittest.TestCase):\n def test_pass(self):\n  print('PASSING_NOISE')\n  p=Path('calls'); p.write_text(p.read_text()+'x' if p.exists() else 'x')\n",
        "discover",
        "-v",
    )
    assert result.returncode == 0
    assert "Ran 1 tests" in result.stdout
    assert "PASSING_NOISE" not in result.stdout
    assert "test_pass" not in result.stdout
    assert (tmp_path / "calls").read_text() == "x"
    assert "test_pass" in log_path(result).read_text()


def test_unittest_failure_and_stderr(tmp_path):
    result = unittest_case(
        tmp_path,
        "import sys\nclass Checks(unittest.TestCase):\n def test_fail(self):\n  print('FAIL_STDOUT')\n  print('FAIL_STDERR',file=sys.stderr)\n  self.assertEqual(1,2)\n",
        "-v",
    )
    assert result.returncode == 1
    assert "FAIL_STDOUT" in result.stdout and "FAIL_STDERR" in result.stdout
    assert "test_fail" in result.stdout and "AssertionError" in result.stdout


@pytest.mark.parametrize("args", [[], ["-b"], ["--buffer"], ["-bv"], ["-vb"], ["discover", "-v", "-b"]])
def test_unittest_buffer_options_preserve_failures(tmp_path, args):
    result = unittest_case(
        tmp_path,
        "import sys\nclass Checks(unittest.TestCase):\n"
        " def test_pass(self):\n  print('PASS_STDOUT')\n  print('PASS_STDERR',file=sys.stderr)\n"
        " def test_fail(self):\n  print('FAIL_STDOUT')\n  print('FAIL_STDERR',file=sys.stderr)\n  self.fail('FAIL_ASSERTION')\n",
        *args,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Ran 2 tests; failures=1, errors=0" in result.stdout
    assert "PASS_STDOUT" not in result.stdout and "PASS_STDERR" not in result.stdout
    assert "test_pass" not in result.stdout
    assert "FAIL_STDOUT" in result.stdout and "FAIL_STDERR" in result.stdout
    assert "Traceback" in result.stdout and "FAIL_ASSERTION" in result.stdout
    assert log_path(result).is_file()


def test_unittest_discovery_error(tmp_path):
    result = unittest_case(tmp_path, "import missing_filter_test_package\n", "discover")
    assert result.returncode == 1
    assert "missing_filter_test_package" in result.stdout


def test_unittest_fixture_error(tmp_path):
    result = unittest_case(
        tmp_path,
        "class Checks(unittest.TestCase):\n @classmethod\n def setUpClass(cls): raise RuntimeError('SETUP_BROKEN')\n def test_pass(self): pass\n",
    )
    assert result.returncode == 1 and "SETUP_BROKEN" in result.stdout


def test_unittest_skips_expected_failures_and_subtests(tmp_path):
    result = unittest_case(
        tmp_path,
        "class Checks(unittest.TestCase):\n @unittest.skip('skip reason')\n def test_skip(self): pass\n @unittest.expectedFailure\n def test_expected(self): self.fail('expected')\n def test_sub(self):\n  with self.subTest(value=1): self.fail('SUBTEST_DETAIL')\n",
    )
    assert result.returncode == 1
    assert "skipped=1" in result.stdout and "expected failures=1" in result.stdout
    assert "skip reason" in result.stdout and "SUBTEST_DETAIL" in result.stdout


def test_unittest_unexpected_success(tmp_path):
    result = unittest_case(
        tmp_path,
        "class Checks(unittest.TestCase):\n @unittest.expectedFailure\n def test_unexpected(self): pass\n",
    )
    assert result.returncode == 1
    assert "Unexpected success:" in result.stdout


def test_unittest_no_tests_and_usage_error(tmp_path):
    result = unittest_case(tmp_path, "# empty\n")
    # The empty-suite exit status differs across Python versions; compare with stdlib.
    original = subprocess.run(
        [sys.executable, "-m", "unittest"], cwd=tmp_path, capture_output=True
    )
    assert result.returncode == original.returncode
    assert "No tests ran" in result.stdout
    result = execute(
        tmp_path, [sys.executable, "-m", "unittest", "--not-a-valid-option"]
    )
    assert result.returncode == 2
    assert (
        "no success inferred" in result.stdout
        and "unrecognized arguments" in result.stdout
    )


def test_unittest_large_failure(tmp_path):
    result = unittest_case(
        tmp_path,
        "class Checks(unittest.TestCase):\n def test_fail(self):\n  print('x'*50000)\n  self.fail('END_FAILURE')\n",
    )
    assert result.returncode == 1 and len(result.stdout) < 8000
    assert "Output omitted" in result.stdout
    assert log_path(result).stat().st_size > 50000


def test_unittest_malformed_and_missing_reports(tmp_path):
    log = tmp_path / "output.log"
    report = tmp_path / "results.json"
    log.write_text("TRACEBACK_DETAIL")
    for content in (None, "broken", "[]", '{"tests_run":0}'):
        if content is not None:
            report.write_text(content)
        assert "no success inferred" in summarize(report, log, 0, 0)
        assert "TRACEBACK_DETAIL" in summarize(report, log, 1, 0)


def test_unittest_crash(tmp_path):
    result = unittest_case(
        tmp_path,
        "import os\nclass Checks(unittest.TestCase):\n def test_crash(self): os._exit(13)\n",
    )
    assert result.returncode == 13 and "no success inferred" in result.stdout


@pytest.mark.parametrize("kind", ["unittest", "mypy"])
def test_adapter_signal_termination(tmp_path, kind):
    if kind == "unittest":
        (tmp_path / "test_wait.py").write_text(
            "import unittest,time\nfrom pathlib import Path\nclass Checks(unittest.TestCase):\n def test_wait(self):\n  Path('ready').touch()\n  time.sleep(30)\n"
        )
        argv = [sys.executable, "-m", "unittest"]
    else:
        executable = tmp_path / "mypy"
        executable.write_text(
            f"#!{sys.executable}\nimport time\nfrom pathlib import Path\nPath('ready').touch()\ntime.sleep(30)\n"
        )
        executable.chmod(0o700)
        argv = [str(executable)]
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "runner.py"), "--", *argv],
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
        assert process.returncode == -signal.SIGTERM
        assert "interrupted" in stdout
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


@pytest.fixture(params=["ruff", "mypy", "pyright"])
def checker(request):
    configured = request.config.getoption("--check-tools-bin")
    path = (
        str(Path(configured) / request.param)
        if configured
        else shutil.which(request.param)
    )
    if not path or not Path(path).exists():
        pytest.skip(f"{request.param} not installed; use --check-tools-bin")
    return request.param, path


def checker_args(kind, path, filename):
    if kind == "ruff":
        return [path, "check", "--isolated", filename]
    if kind == "mypy":
        return [path, "--no-incremental", filename]
    return [path, filename]


def test_real_checker_success_and_diagnostics(tmp_path, checker):
    kind, path = checker
    file = tmp_path / "sample.py"
    file.write_text("value: int = 1\n")
    result = execute(tmp_path, checker_args(kind, path, file.name))
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"{kind} exit status: 0" in result.stdout
    file.write_text("import os\nvalue: int = 'wrong'\n")
    result = execute(tmp_path, checker_args(kind, path, file.name))
    assert result.returncode == 1, result.stdout + result.stderr
    assert "sample.py" in result.stdout
    assert (
        "F401" in result.stdout if kind == "ruff" else "type" in result.stdout.lower()
    )


def test_real_checker_invalid_config(tmp_path, checker):
    kind, path = checker
    (tmp_path / "sample.py").write_text("value: int = 1\n")
    config = tmp_path / ("pyrightconfig.json" if kind == "pyright" else "invalid.toml")
    config.write_text("this is [not valid configuration")
    if kind == "ruff":
        args = [path, "check", "--config", str(config), "sample.py"]
    elif kind == "mypy":
        args = [path, "--config-file", str(config), "sample.py"]
    else:
        args = [path, "--project", str(config), "sample.py"]
    original = subprocess.run(
        args, cwd=tmp_path, capture_output=True, text=True, timeout=30
    )
    result = execute(tmp_path, args)
    assert result.returncode == original.returncode
    for stream in (original.stdout, original.stderr):
        if stream.strip():
            assert stream.strip() in result.stdout


def test_real_checker_large_diagnostics(tmp_path, checker):
    kind, path = checker
    if kind == "ruff":
        source = "".join(f"import unused_module_{i}\n" for i in range(300))
    else:
        source = "".join(f"value_{i}: int = 'wrong'\n" for i in range(300))
    (tmp_path / "sample.py").write_text(source)
    result = execute(tmp_path, checker_args(kind, path, "sample.py"))
    assert result.returncode == 1
    assert "Output omitted" in result.stdout and len(result.stdout) < 8000
    assert log_path(result).stat().st_size > 8000


def test_text_adapter_preserves_early_and_late_errors(tmp_path):
    file = tmp_path / "output.log"
    file.write_text("FIRST_ERROR\n" + "noise\n" * 10000 + "LAST_ERROR\n")
    output = log_excerpt(file)
    assert "FIRST_ERROR" in output and "LAST_ERROR" in output
    assert len(output) <= 6500 and "Output omitted" in output


def test_diagnostic_command_runs_once_and_inherits_environment(tmp_path):
    executable = tmp_path / "mypy"
    executable.write_text(
        f"#!{sys.executable}\nfrom pathlib import Path\nimport os,sys\np=Path('calls');p.write_text(p.read_text()+'x' if p.exists() else 'x')\nprint('ENV',os.environ.get('CHECK_FILTER_MARKER'))\nprint('ARGS',repr(sys.argv[1:]))\nprint('ERROR_DIAGNOSTIC',file=sys.stderr)\nsys.exit(2)\n"
    )
    executable.chmod(0o700)
    environment = {
        **os.environ,
        "CHECK_FILTER_MARKER": "inherited",
        "TMPDIR": str(tmp_path),
    }
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "runner.py"),
            "--",
            str(executable),
            "file with spaces.py",
        ],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 2
    assert "inherited" in result.stdout and "file with spaces.py" in result.stdout
    assert "ERROR_DIAGNOSTIC" in result.stdout
    assert (tmp_path / "calls").read_text() == "x"
