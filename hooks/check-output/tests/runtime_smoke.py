"""Exercise the real Codex tool loop using a local deterministic model stub.

No language model or external API is called. The stub requests exactly one
check command at a time, records tool results, and ends the turn.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import json
import os
import re
import shlex
from pathlib import Path
import subprocess
import tempfile
import threading
import time


def smoke(
    binary,
    tools_bin=None,
    workspace=None,
    jvm_tools_root=None,
    only_kind=None,
    dotnet_tools_root=None,
):
    requests = []
    with tempfile.TemporaryDirectory(
        prefix="python-hook-smoke-", dir=workspace
    ) as temporary:
        cwd = Path(temporary)
        (cwd / "test_smoke.py").write_text(
            "def test_ok():\n print('PASSING_NOISE_MUST_STAY_IN_LOG')\n\ndef test_fail():\n print('FAILING_OUTPUT_MUST_BE_VISIBLE')\n assert 1 == 2\n"
        )
        (cwd / "test_unit.py").write_text(
            "import unittest\nclass Checks(unittest.TestCase):\n def test_ok(self): print('PASSING_NOISE_MUST_STAY_IN_LOG')\n def test_fail(self):\n  print('FAILING_OUTPUT_MUST_BE_VISIBLE')\n  self.assertEqual(1,2)\n"
        )
        (cwd / "sample.py").write_text("import os\nvalue: int = 'wrong'\n")
        (cwd / "clean.py").write_text("value: int = 1\n")
        cases = [
            (
                "python3 -m pytest -q -rP test_smoke.py",
                "pytest",
                1,
                "FAILING_OUTPUT_MUST_BE_VISIBLE",
            ),
            (
                "python3 -m pytest -q -rP test_smoke.py::test_ok",
                "pytest",
                0,
                "1 passed",
            ),
            (
                "python3 -m unittest -v test_unit",
                "unittest",
                1,
                "FAILING_OUTPUT_MUST_BE_VISIBLE",
            ),
            (
                "python3 -m unittest -v test_unit.Checks.test_ok",
                "unittest",
                0,
                "Ran 1 tests",
            ),
        ]
        if tools_bin:
            for tool, diagnostic in (
                ("ruff", "F401"),
                ("mypy", "assignment"),
                ("pyright", "reportAssignmentType"),
            ):
                prefix = [str(Path(tools_bin) / tool)]
                if tool == "ruff":
                    prefix += ["check", "--isolated"]
                for filename, code, expected in (
                    ("sample.py", 1, diagnostic),
                    ("clean.py", 0, None),
                ):
                    cases.append(
                        (shlex.join([*prefix, filename]), tool, code, expected)
                    )

        if jvm_tools_root:
            from jvm_fixtures import maven, gradle, build_command

            tools = Path(jvm_tools_root)
            for tool, builder, wrapper in (
                ("maven", maven, "mvnw"),
                ("gradle", gradle, "gradlew"),
            ):
                project = cwd / tool
                project.mkdir()
                builder(project, tools)
                prefix = build_command(tool, tools)
                prefix[0] = str(project / wrapper)
                prefix += ["--offline"]
                if tool == "maven":
                    prefix += ["-f", str(project / "pom.xml")]
                else:
                    prefix += [
                        "-p",
                        str(project),
                        "--gradle-user-home",
                        str(tools / "gradle-home"),
                    ]
                phase = "verify" if tool == "maven" else "test"
                cases.append(
                    (
                        shlex.join([*prefix, phase]),
                        tool,
                        0,
                        "4 passed" if tool == "maven" else "3 passed",
                    )
                )
                if tool == "gradle":
                    cases.append(
                        (
                            shlex.join([*prefix, "test"]),
                            tool,
                            0,
                            "no fresh test execution inferred",
                        )
                    )
                failure = "-Dprobe.fail=true" if tool == "maven" else "-PprobeFail=true"
                cases.append(
                    (
                        shlex.join([*prefix, failure, "test"]),
                        tool,
                        1,
                        "UNIT_PROBE_FAILURE",
                    )
                )

        runtime_env = os.environ.copy()
        if dotnet_tools_root:
            from csharp_fixtures import dotnet, environment, write

            project = cwd / "csharp"
            project.mkdir()
            dotnet(project, "xunit")
            source = project / "Probe.cs"
            source.write_text(
                source.read_text().replace(
                    'Environment.GetEnvironmentVariable("CSHARP_FAIL") == "1"', "true"
                )
            )
            runtime_env = environment(Path(dotnet_tools_root))
            # Restore once outside the sandbox; tool calls then use the fixture's cache.
            restored = subprocess.run(
                ["dotnet", "restore", str(project / "Probe.csproj")],
                env=runtime_env,
                capture_output=True,
                text=True,
                timeout=180,
            )
            if restored.returncode:
                raise AssertionError(restored.stdout + restored.stderr)
            prefix = [
                "dotnet",
                "test",
                str(project / "Probe.csproj"),
                "--no-restore",
                "--logger",
                "trx",
            ]
            cases += [
                (
                    shlex.join(
                        [
                            *prefix,
                            "--filter",
                            "FullyQualifiedName=FixtureChecks.Passing",
                        ]
                    ),
                    "dotnet-test",
                    0,
                    "1 passed",
                ),
                (shlex.join(prefix), "dotnet-test", 1, "CSHARP_FAILURE_DETAIL"),
            ]
            broken = cwd / "broken"
            write(
                broken,
                "Broken.csproj",
                '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup></Project>',
            )
            write(broken, "Broken.cs", "class Broken { invalid syntax }")
            cases.append(
                (
                    shlex.join(
                        [
                            "dotnet",
                            "build",
                            str(broken / "Broken.csproj"),
                            "--ignore-failed-sources",
                        ]
                    ),
                    "dotnet-build",
                    1,
                    "error CS",
                )
            )

        if only_kind:
            cases = [case for case in cases if case[1] == only_kind]
            if not cases:
                raise ValueError("No cases selected")

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                request = json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                )
                requests.append(request)
                index = len(requests)
                results = [
                    item
                    for item in request.get("input", [])
                    if item.get("type") == "function_call_output"
                ]
                completed = {item.get("call_id") for item in results}
                next_case = next(
                    (
                        i
                        for i in range(len(cases))
                        if f"call_check_{i}" not in completed
                    ),
                    None,
                )
                if next_case is not None:
                    item = {
                        "type": "function_call",
                        "id": f"fc_check_{next_case}",
                        "call_id": f"call_check_{next_case}",
                        "namespace": "functions",
                        "name": "exec_command",
                        "arguments": json.dumps(
                            {
                                "cmd": cases[next_case][0],
                                "yield_time_ms": 30000,
                                "max_output_tokens": 4000,
                            }
                        ),
                    }
                else:
                    item = {
                        "type": "message",
                        "id": "msg_done",
                        "role": "assistant",
                        "status": "completed",
                        "content": [
                            {
                                "type": "output_text",
                                "text": "Local runtime smoke complete.",
                                "annotations": [],
                            }
                        ],
                    }
                response = {
                    "id": f"resp_{index}",
                    "object": "response",
                    "created_at": int(time.time()),
                    "model": request.get("model"),
                    "status": "completed",
                    "output": [item],
                    "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
                }
                events = [
                    (
                        "response.created",
                        {
                            "response": {
                                **response,
                                "status": "in_progress",
                                "output": [],
                            }
                        },
                    ),
                    ("response.output_item.added", {"output_index": 0, "item": item}),
                    ("response.output_item.done", {"output_index": 0, "item": item}),
                    ("response.completed", {"response": response}),
                ]
                data = "".join(
                    f"event: {name}\ndata: {json.dumps({'type': name, **body})}\n\n"
                    for name, body in events
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        provider = f'{{name="Local deterministic hook test",base_url="http://127.0.0.1:{server.server_port}/v1",wire_api="responses"}}'
        command = [
            binary,
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--json",
            "-C",
            str(cwd),
            "-s",
            "workspace-write",
            "-c",
            'model_provider="pytest_hook_smoke"',
            "-c",
            f"model_providers.pytest_hook_smoke={provider}",
            "-c",
            "mcp_servers.unityMCP.enabled=false",
            "-c",
            "mcp_servers.node_repl.enabled=false",
            "-c",
            "features.apps=false",
            "-c",
            "features.plugins=false",
            "-c",
            "notify=[]",
            "Run the deterministic local tool protocol smoke test.",
        ]
        if jvm_tools_root or dotnet_tools_root:
            # Gradle and VSTest need local coordination sockets even offline.
            # This changes only the disposable runtime's policy.
            command[2:2] = ["-c", "sandbox_workspace_write.network_access=true"]
        try:
            result = subprocess.run(
                command, env=runtime_env, capture_output=True, text=True, timeout=180
            )
        finally:
            server.shutdown()
            server.server_close()
        # Inspect returned tool output only; never print prompt or user configuration.
        returned = {
            item.get("call_id"): str(item.get("output", ""))
            for request in requests
            for item in request.get("input", [])
            if item.get("type") == "function_call_output"
        }
        if result.returncode != 0 or len(returned) != len(cases):
            print(result.stdout[-5000:])
            print(result.stderr[-1500:])
            raise AssertionError(
                f"Smoke failed: exit={result.returncode}, outputs={len(returned)}/{len(cases)}"
            )
        created_logs = set()
        try:
            for index, (command, tool, code, expected) in enumerate(cases):
                text = returned[f"call_check_{index}"]
                assert "Full log:" in text, text
                assert f"{tool} exit status: {code}" in text, text
                if expected:
                    assert expected in text, text
                assert "PASSING_NOISE_MUST_STAY_IN_LOG" not in text, text
                assert "SUCCESS_CAPTURE_NOISE" not in text, text
                created_logs.update(re.findall(r"Full log: ([^\s\\]+)", text))
                print(
                    f"PASS: {tool}, exit={code}; globally installed hook filtered the real tool result."
                )
        finally:
            for filename in created_logs:
                folder = Path(filename).parent
                if folder.name.startswith("run-") and folder.parent.name.startswith(
                    "codex-pytest-output-"
                ):
                    for name in (
                        "output.log",
                        "results.xml",
                        "results.json",
                        "complete",
                    ):
                        (folder / name).unlink(missing_ok=True)
                    if folder.exists():
                        folder.rmdir()
        print(
            f"Verified {len(cases)} tool calls; no language model or external API used."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", default="/usr/lib/chatgpt/resources/codex")
    parser.add_argument("--tools-bin")
    parser.add_argument("--jvm-tools-root")
    parser.add_argument("--dotnet-tools-root")
    parser.add_argument("--only-kind")
    parser.add_argument(
        "--workspace",
        help="Create disposable fixtures inside this workspace rather than /tmp",
    )
    args = parser.parse_args()
    smoke(
        args.binary,
        args.tools_bin,
        args.workspace,
        args.jvm_tools_root,
        args.only_kind,
        args.dotnet_tools_root,
    )
