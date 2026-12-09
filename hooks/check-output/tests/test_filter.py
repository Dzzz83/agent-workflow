import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import hook
import runner
import install


@pytest.mark.parametrize("command", ["pytest -q tests/", "python -m pytest -q", "/project/.venv/bin/python3.12 -m pytest test_one.py", "'.venv/bin/pytest' 'tests/test file.py'"])
def test_simple_commands(command):
    assert hook.pytest_command(command)


@pytest.mark.parametrize("command", ["echo pytest", "pytest; echo done", "pytest && echo done", "pytest | tail", "pytest > output", "pytest $TARGET", "pytest `echo x`", "pytest *.py", "pytest\necho done", "X=1 pytest", "uv run pytest", "python script.py", "pytest --junitxml=mine.xml", "pytest --collect-only", "pytest --help", "pytest 'unterminated", "pytest -s", "pytest -qs", "pytest --capture=no", "pytest --pdb", "pytest --trace"])
def test_unsupported_commands_unchanged(command):
    assert hook.pytest_command(command) is None


def test_hook_contract_and_other_fields():
    event = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "python -m pytest -q", "workdir": "/somewhere", "yield_time_ms": 1000}}
    result = hook.handle(event)["hookSpecificOutput"]
    assert result["permissionDecision"] == "allow"
    assert "runner.py" in result["updatedInput"]["command"]
    assert result["updatedInput"]["workdir"] == "/somewhere"
    assert result["updatedInput"]["yield_time_ms"] == 1000
    assert hook.handle({**event, "hook_event_name": "PostToolUse"}) == {}
    assert hook.handle({**event, "tool_name": "mcp__unrelated"}) == {}


def test_invalid_event_fails_open():
    result = subprocess.run([sys.executable, str(ROOT / "hook.py")], input="invalid json", capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(result.stdout) == {}


def execute(tmp_path, source, *args):
    (tmp_path / "test_example.py").write_text(source)
    environment = {**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "TMPDIR": str(tmp_path)}
    result = subprocess.run([sys.executable, str(ROOT / "runner.py"), "--", sys.executable, "-m", "pytest", "-q", *args], cwd=tmp_path, env=environment, text=True, capture_output=True, timeout=20)
    return result


def saved_log(result):
    return Path(next(line.removeprefix("Full log: ") for line in result.stdout.splitlines() if line.startswith("Full log: ")))


def test_passing_output_hidden_and_run_once(tmp_path):
    result = execute(tmp_path, "from pathlib import Path\ndef test_ok():\n print('PASSING_NOISE')\n p=Path('calls'); p.write_text(p.read_text()+'x' if p.exists() else 'x')\n", "-rP")
    assert result.returncode == 0
    assert "1 passed" in result.stdout
    assert "PASSING_NOISE" not in result.stdout
    assert "PASSING_NOISE" in saved_log(result).read_text()
    assert (tmp_path / "calls").read_text() == "x"


def test_failure_diagnostics_and_exit_status(tmp_path):
    result = execute(tmp_path, "def test_fail():\n print('FAILURE_DETAIL')\n assert 1 == 2\n")
    assert result.returncode == 1
    assert "test_fail" in result.stdout
    assert "assert 1 == 2" in result.stdout
    assert "FAILURE_DETAIL" in result.stdout


def test_fixture_error(tmp_path):
    result = execute(tmp_path, "import pytest\n@pytest.fixture\ndef broken():\n raise RuntimeError('FIXTURE_BROKEN')\ndef test_example(broken): pass\n")
    assert result.returncode == 1
    assert "FIXTURE_BROKEN" in result.stdout


def test_collection_error(tmp_path):
    result = execute(tmp_path, "import missing_module_filter_fixture\n")
    assert result.returncode == 2
    assert "missing_module_filter_fixture" in result.stdout


def test_no_tests(tmp_path):
    result = execute(tmp_path, "# no tests\n")
    assert result.returncode == 5
    assert "No test cases" in result.stdout


def test_usage_error(tmp_path):
    result = execute(tmp_path, "", "--invalid-filter-fixture-option")
    assert result.returncode == 4
    assert "no success inferred" in result.stdout
    assert "unrecognized arguments" in result.stdout


def test_skips_and_expected_failures(tmp_path):
    result = execute(tmp_path, "import pytest\n@pytest.mark.skip(reason='example')\ndef test_skip(): pass\n@pytest.mark.xfail\ndef test_expected(): assert False\n")
    assert result.returncode == 0
    assert "skipped" in result.stdout
    assert "xfailed" in result.stdout


def test_large_failure_is_bounded(tmp_path):
    result = execute(tmp_path, "def test_fail():\n print('x' * 50000)\n assert False\n")
    assert result.returncode == 1
    assert len(result.stdout) < 8000
    assert "Output omitted" in result.stdout
    assert saved_log(result).stat().st_size > 50000


def test_missing_and_malformed_reports(tmp_path):
    log = tmp_path / "output.log"
    log.write_text("CRASH_DIAGNOSTIC")
    report = tmp_path / "results.xml"
    assert "no success inferred" in runner.summarize(report, log, 0, 1)
    report.write_text("<broken")
    assert "CRASH_DIAGNOSTIC" in runner.summarize(report, log, 1, 1)


def test_crash(tmp_path):
    result = execute(tmp_path, "import os\ndef test_crash(): os._exit(13)\n")
    assert result.returncode == 13
    assert "no success inferred" in result.stdout


def test_interruption(tmp_path):
    (tmp_path / "test_wait.py").write_text("from pathlib import Path\nimport time\ndef test_wait():\n Path('ready').touch()\n time.sleep(30)\n")
    process = subprocess.Popen([sys.executable, str(ROOT / "runner.py"), "--", sys.executable, "-m", "pytest", "-q"], cwd=tmp_path, env={**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "TMPDIR": str(tmp_path)}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.monotonic() + 10
        while not (tmp_path / "ready").exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(.02)
        assert (tmp_path / "ready").exists()
        process.send_signal(signal.SIGINT)
        stdout, stderr = process.communicate(timeout=10)
        assert process.returncode == 2
        assert "interrupted" in stdout
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


def test_retention_only_completed_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(runner.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(runner, "MAX_RUNS", 2)
    first = runner.log_directory()
    (first / "output.log").write_text("old")
    (first / "complete").touch()
    active = runner.log_directory()
    finished = runner.log_directory()
    (finished / "complete").touch()
    runner.log_directory()
    assert not first.exists()
    assert active.exists()
    assert finished.exists()


def test_install_preserves_other_hooks_and_is_idempotent(tmp_path):
    config = tmp_path / "hooks.json"
    original = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "existing-command"}]}]}}
    config.write_text(json.dumps(original))
    installed = install.install(tmp_path)
    assert (installed / "runner.py").is_file()
    assert (installed / "adapters.py").is_file()
    assert (installed / "unittest_bridge.py").is_file()
    updated = json.loads(config.read_text())
    assert updated["hooks"]["Stop"] == original["hooks"]["Stop"]
    install.install(tmp_path)
    assert len(json.loads(config.read_text())["hooks"]["PreToolUse"]) == 1
    assert len(list(tmp_path.glob("hooks.json.before-*"))) == 1


def test_install_rejects_invalid_config(tmp_path):
    config = tmp_path / "hooks.json"
    config.write_text("broken")
    with pytest.raises(ValueError):
        install.install(tmp_path)
    assert config.read_text() == "broken"


def test_install_upgrade_replaces_only_our_handler(tmp_path):
    old = tmp_path / "hooks" / "pytest-output-filter-old" / "hook.py"
    document = {"hooks": {"PreToolUse": [{"matcher": "^Bash$", "hooks": [{"command": f"/usr/bin/python3 {old}", "type": "command"}]}, {"matcher": "Bash", "hooks": [{"command": "another-hook", "type": "command"}]}]}}
    (tmp_path / "hooks.json").write_text(json.dumps(document))
    install.install(tmp_path)
    groups = json.loads((tmp_path / "hooks.json").read_text())["hooks"]["PreToolUse"]
    assert len(groups) == 2
    assert groups[1]["hooks"][0]["command"] == "another-hook"
