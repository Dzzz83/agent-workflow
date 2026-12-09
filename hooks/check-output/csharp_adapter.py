"""Summarize C# checks, preserving runner semantics and evidence freshness."""

from collections import Counter
import json
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from csharp_commands import option
from csharp_reports import read_report, signature, snapshot
from output import clipped, log_excerpt


def absolute(value):
    return os.path.abspath(value)


def prepare(tool, argv, folder):
    command = list(argv)
    state = {"roots": [], "files": [], "dirs": [], "editor_log": None}
    if tool == "unity-test":
        project = Path(option(argv, "-projectPath") or Path.cwd()).absolute()
        result = option(argv, "-testResults")
        if result is None:
            result = str(folder / "results.xml")
            command += ["-testResults", result]
        # TestRunnerApi resolves explicit relative XML paths under the project.
        state["files"] = [
            str(project / result) if not Path(result).is_absolute() else result
        ]
        editor_log = option(argv, "-logFile")
        if editor_log is None:
            command += ["-logFile", "-"]
        elif editor_log != "-":
            state["editor_log"] = absolute(editor_log)
            state["editor_before"] = signature(Path(state["editor_log"]))
    elif tool == "dotnet-test":
        state["roots"] = [str(Path.cwd())]
        for arg in argv[2:]:
            if arg.endswith((".csproj", ".fsproj", ".vbproj", ".sln", ".slnx")):
                state["roots"].append(absolute(Path(arg).parent))
        directory = option(argv, "--results-directory")
        if directory:
            state["dirs"].append(absolute(directory))
        # Do not inject VSTest flags into MTP or add reporter dependencies.
    state["before"], state["notices"] = snapshot(
        state["roots"], state["files"], state["dirs"]
    )
    report = folder / "results.json"
    report.write_text(json.dumps(state))
    return command, report


def diagnostics(log):
    pattern = re.compile(
        r"\b(?:error|warning)\b|exception|failed|aborted|cancelled|No .*licen[sc]e|licen[sc]e.*(?:missing|expired|invalid)|No test|Skipped|Test summary:|Passed!|Failed!|Build succeeded|Build FAILED|Total tests:",
        re.I,
    )
    head, tail = "", ""
    with log.open(errors="replace") as stream:
        for line in stream:
            line = re.sub(r"\x1b\[[0-9;]*m", "", line)
            if pattern.search(line):
                if len(head) < 3000:
                    head = (head + line)[:3000]
                else:
                    tail = (tail + line)[-3000:]
    return head + ("\n[Additional diagnostics; see full log.]\n" + tail if tail else "")


def summarize(tool, report, log, code, elapsed):
    header = f"{tool} exit status: {code}; duration: {elapsed:.2f}s"
    try:
        state = json.loads(report.read_text())
        current, notices = snapshot(state["roots"], state["files"], state["dirs"])
        fresh = [
            name
            for name, stamp in current.items()
            if state["before"].get(name) != stamp
        ]
        counts = Counter()
        details = ""
        valid = 0
        for name in fresh:
            if tool == "dotnet-test" and "merged" in {
                part.lower() for part in Path(name).parts
            }:
                notices.append(
                    f"Merged TRX excluded to avoid counting raw and merged results twice: {name}"
                )
                continue
            try:
                found, text, warnings = read_report(name, tool == "unity-test")
                counts.update(found)
                valid += 1
                if len(details) < 7000:
                    details += clipped(text) + "\n"
                notices.extend(warnings)
            except (OSError, ValueError, ET.ParseError) as error:
                notices.append(f"Cannot read {name}: {error}")
        unchanged = len(current) - len(fresh)
        if tool == "dotnet-build":
            summary = "Build check; no test execution inferred."
        elif valid:
            summary = (
                "New/changed reports: "
                + (", ".join(f"{n} {key}" for key, n in counts.items()) or "no cases")
                + f" ({valid} reports)."
            )
        else:
            summary = "No new/changed readable test reports; no test success inferred from reports. Console evidence follows."
        if unchanged:
            summary += f" Ignored {unchanged} unchanged reports."
        if code == 0 and (counts["failed/error"] or counts["run/suite failures"]):
            details += "Command exited zero but reports contain failures; do not treat tests as passing.\n"
        if not valid or notices:
            details += "Console excerpt:\n" + log_excerpt(log, 2500) + "\n"
        details += "Console diagnostics:\n" + diagnostics(log)
        if code != 0 and not (counts["failed/error"] or counts["run/suite failures"]):
            details += "\nNon-success console excerpt:\n" + log_excerpt(log, 2000)
        editor_log = state["editor_log"]
        if editor_log and signature(Path(editor_log)) != state.get("editor_before"):
            if signature(Path(editor_log)):
                details += (
                    "\nNew/changed Editor diagnostics (may include earlier content):\n"
                    + clipped(diagnostics(Path(editor_log)), 2500)
                )
                if not valid or (code != 0 and not counts["failed/error"]):
                    details += "\nEditor log excerpt:\n" + log_excerpt(
                        Path(editor_log), 1500
                    )
                summary += f" Editor log: {editor_log}."
        elif editor_log:
            notices.append(
                "Editor log missing/unchanged; previous log content ignored."
            )
        notices = state["notices"] + notices
        state.update(
            {
                "fresh_reports": fresh,
                "unchanged_reports_ignored": unchanged,
                "counts": dict(counts),
                "notices": notices,
            }
        )
        report.write_text(json.dumps(state))
        return (
            f"{header}\n{summary}\n{clipped(details + chr(10).join(notices))}".rstrip()
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        return f"{header}\nResults unavailable ({error}); no test success inferred.\n{log_excerpt(log)}"
