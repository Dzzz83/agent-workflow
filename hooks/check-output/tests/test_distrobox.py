import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

import pytest

import hook

ROOT = Path(__file__).resolve().parents[1]


def rewritten(command):
    event = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "workdir": "/project", "yield_time_ms": 1000},
    }
    return hook.handle(event)


@pytest.mark.parametrize("prefix", [
    "distrobox enter ros-noetic --",
    "/usr/bin/distrobox enter --name ros-noetic -T --",
    "distrobox-enter -n ros-noetic --clean-path -e",
    "distrobox enter -T ros-noetic --exec",
    "distrobox enter ros-noetic --no-workdir --",
])
def test_container_prefix_and_inner_arguments_preserved(prefix):
    inner = ["/usr/bin/python3", "-m", "unittest", "-b", "test module.py"]
    result = rewritten(prefix + " " + shlex.join(inner))["hookSpecificOutput"]
    inputs = result["updatedInput"]
    assert shlex.split(inputs["command"]) == [
        *shlex.split(prefix), "/usr/bin/python3", str(ROOT / "runner.py"), "--", *inner,
    ]
    assert inputs["workdir"] == "/project"
    assert inputs["yield_time_ms"] == 1000


@pytest.mark.parametrize("command", [
    "distrobox enter ros-noetic",
    "distrobox enter -- python3 -m unittest",
    "distrobox enter --name -- python3 -m unittest",
    "distrobox enter --name '' -- python3 -m unittest",
    "distrobox enter ros-noetic python3 -m unittest",
    "distrobox enter ros-noetic -- bash -lc 'python3 -m unittest'",
    "distrobox enter ros-noetic -- sh -c 'source setup.sh; python3 -m unittest'",
    "distrobox enter --dry-run ros-noetic -- python3 -m unittest",
    "distrobox enter --root ros-noetic -- python3 -m unittest",
    "distrobox enter -a '--env X=value' ros-noetic -- python3 -m unittest",
    "distrobox enter ros-noetic -- python3 -m unittest -c",
    "distrobox enter ros-noetic -- pytest -s",
    "distrobox enter ros-noetic -- pytest --junitxml=mine.xml",
    "distrobox enter ros-noetic -- python3 -m unittest --help",
    "distrobox enter ros-noetic -- echo hello",
    "distrobox enter ros-noetic -- python3 -m unittest | tail",
    "distrobox enter ros-noetic -- python3 -m unittest $TESTS",
])
def test_unsupported_container_commands_unchanged(command):
    assert rewritten(command) == {}


def test_container_launcher_preserves_environment_cwd_stdin_and_status(tmp_path):
    # A launcher fixture checks the command boundary; the optional test below
    # separately exercises an actual container.
    launcher = tmp_path / "distrobox"
    launcher.write_text(
        f"#!{sys.executable}\nimport os,sys\n"
        "from pathlib import Path\n"
        "Path('prefix.json').write_text(__import__('json').dumps(sys.argv[1:4]))\n"
        "os.execvp(sys.argv[4], sys.argv[4:])\n"
    )
    launcher.chmod(0o700)
    checker = tmp_path / "mypy"
    checker.write_text(
        f"#!{sys.executable}\nimport os,sys\nfrom pathlib import Path\n"
        "print(os.environ['FILTER_TEST_MARKER'],os.getcwd(),sys.stdin.read(),repr(sys.argv[1:]))\n"
        "Path('calls').write_text('once')\nsys.exit(7)\n"
    )
    checker.chmod(0o700)
    command = shlex.join([str(launcher), "enter", "fixture", "--", str(checker), "file with spaces.py"])
    updated = rewritten(command)["hookSpecificOutput"]["updatedInput"]["command"]
    result = subprocess.run(
        shlex.split(updated), cwd=tmp_path, input="STDIN_MARKER", capture_output=True,
        text=True, env={**os.environ, "TMPDIR": str(tmp_path), "FILTER_TEST_MARKER": "ENV_MARKER"},
        timeout=30,
    )
    assert result.returncode == 7, result.stdout + result.stderr
    for marker in ["ENV_MARKER", str(tmp_path), "STDIN_MARKER", "file with spaces.py"]:
        assert marker in result.stdout
    assert json.loads((tmp_path / "prefix.json").read_text()) == ["enter", "fixture", "--"]
    assert (tmp_path / "calls").read_text() == "once"


@pytest.mark.parametrize("buffer_args", [[], ["-b"], ["--buffer"]])
def test_real_distrobox_unittest(request, buffer_args):
    container = request.config.getoption("--distrobox-container")
    if not container:
        pytest.skip("use --distrobox-container for real container verification")
    executable = shutil.which("distrobox")
    assert executable, "Distrobox is required for requested container verification"
    prefix = [executable, "enter", container, "--"]
    # The home/workspace is shared; the host's /tmp usually is not.
    with tempfile.TemporaryDirectory(prefix="distrobox-fixture-", dir=ROOT) as directory:
        folder = Path(directory)
        (folder / "test_fixture.py").write_text(
            "import sys,unittest\nfrom pathlib import Path\n"
            "class Checks(unittest.TestCase):\n"
            " def test_pass(self):\n  print('PASS_STDOUT')\n  print('PASS_STDERR',file=sys.stderr)\n"
            "  p=Path('calls');p.write_text(p.read_text()+'x' if p.exists() else 'x')\n"
            " def test_fail(self):\n  print('FAIL_STDOUT')\n  print('FAIL_STDERR',file=sys.stderr)\n"
            "  self.fail('FAIL_ASSERTION')\n"
        )
        inner = ["/usr/bin/python3", "-m", "unittest", "-v", *buffer_args]
        original = subprocess.run(prefix + inner, cwd=folder, capture_output=True, text=True, timeout=60)
        assert original.returncode == 1, original.stdout + original.stderr
        assert "test_pass" in original.stderr
        assert ("PASS_STDOUT" in original.stdout + original.stderr) == (not buffer_args)
        (folder / "calls").unlink()
        command = shlex.join(prefix + inner)
        updated = rewritten(command)["hookSpecificOutput"]["updatedInput"]["command"]
        result = subprocess.run(shlex.split(updated), cwd=folder, capture_output=True, text=True, timeout=60)
        assert result.returncode == original.returncode, result.stdout + result.stderr
        assert "Ran 2 tests; failures=1, errors=0" in result.stdout
        for marker in ["FAIL_STDOUT", "FAIL_STDERR", "FAIL_ASSERTION", "Traceback"]:
            assert marker in result.stdout
        assert "test_pass" not in result.stdout
        assert "PASS_STDOUT" not in result.stdout and "PASS_STDERR" not in result.stdout
        assert (folder / "calls").read_text() == "x"
        log = next(line[len("Full log: "):] for line in result.stdout.splitlines() if line.startswith("Full log: "))
        # Inspect and remove only this fixture's wrapper artifacts inside the container.
        inspect = (
            "import json,pathlib,shutil,sys; p=pathlib.Path(sys.argv[1]); "
            "print(json.dumps({'log':p.read_text(),'report':json.loads(p.with_name('results.json').read_text())})); "
            "shutil.rmtree(str(p.parent))"
        )
        saved = subprocess.run(prefix + ["/usr/bin/python3", "-c", inspect, log], cwd=folder, capture_output=True, text=True, timeout=30)
        assert saved.returncode == 0, saved.stderr
        data = json.loads(saved.stdout)
        assert "test_pass" in data["log"] and "FAIL_ASSERTION" in data["log"]
        assert data["report"]["tests_run"] == 2
        assert len(data["report"]["failures"]) == 1


@pytest.mark.parametrize("args,expected", [
    (["-b", "test_fixture.Checks.test_pass"], "Ran 1 tests; failures=0, errors=0"),
    (["discover", "--buffer", "-p", "no_tests.py"], "No tests ran"),
    (["-b", "--not-a-valid-option"], "unrecognized arguments"),
])
def test_real_distrobox_boundaries(request, args, expected):
    container = request.config.getoption("--distrobox-container")
    if not container:
        pytest.skip("use --distrobox-container for real container verification")
    prefix = ["distrobox", "enter", container, "--"]
    with tempfile.TemporaryDirectory(prefix="distrobox-fixture-", dir=ROOT) as directory:
        folder = Path(directory)
        (folder / "test_fixture.py").write_text(
            "import unittest\nclass Checks(unittest.TestCase):\n"
            " def test_pass(self): print('PASS_NOISE')\n"
        )
        inner = ["/usr/bin/python3", "-m", "unittest", *args]
        original = subprocess.run(prefix + inner, cwd=folder, capture_output=True, text=True, timeout=60)
        updated = rewritten(shlex.join(prefix + inner))["hookSpecificOutput"]["updatedInput"]["command"]
        result = subprocess.run(shlex.split(updated), cwd=folder, capture_output=True, text=True, timeout=60)
        assert result.returncode == original.returncode, result.stdout + result.stderr
        assert expected in result.stdout
        assert "PASS_NOISE" not in result.stdout
        log = next(line[len("Full log: "):] for line in result.stdout.splitlines() if line.startswith("Full log: "))
        cleanup = subprocess.run(
            prefix + ["/usr/bin/python3", "-c", "import shutil,sys; from pathlib import Path; shutil.rmtree(str(Path(sys.argv[1]).parent))", log],
            cwd=folder, capture_output=True, text=True, timeout=30,
        )
        assert cleanup.returncode == 0, cleanup.stderr
