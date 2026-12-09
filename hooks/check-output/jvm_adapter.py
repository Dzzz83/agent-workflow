"""Summarize fresh JVM results while keeping build diagnostics and task status."""

import json
from pathlib import Path
import re

from jvm_commands import project_roots
from jvm_reports import read_reports, snapshot
from output import clipped, log_excerpt


def prepare(tool, argv, folder):
    roots = project_roots(tool, argv, Path.cwd())
    before, notices = snapshot(tool, roots)
    report = folder / "results.json"
    report.write_text(
        json.dumps({"roots": roots, "before": before, "notices": notices})
    )
    return argv, report  # No build arguments, tasks, or test settings are changed.


def console_diagnostics(log):
    selected = []
    context = False
    pattern = re.compile(
        r"\[(?:ERROR|WARNING)\]|^e: |\berror:|^FAILURE:|^> Task .* (?:UP-TO-DATE|FROM-CACHE|SKIPPED|NO-SOURCE|FAILED)$|Tests are skipped|No tests to run|BUILD (?:SUCCESS|FAILURE|SUCCESSFUL|FAILED)"
    )
    # Keep a bounded head and tail of selected diagnostics, not an unbounded list.
    head, tail = "", ""
    with log.open(errors="replace") as stream:
        for line in stream:
            clean = re.sub(r"\x1b\[[0-9;]*m", "", line)
            if clean.startswith("* What went wrong:"):
                context = True
            if clean.startswith("* Try:"):
                context = False
            if context or pattern.search(clean):
                if len(head) < 3500:
                    head = (head + clean)[:3500]
                else:
                    tail = (tail + clean)[-3500:]
    if tail:
        selected = [
            head,
            "[Additional console diagnostics; see full log if omitted.]\n",
            tail,
        ]
    else:
        selected = [head]
    return "".join(selected).strip()


def summarize(tool, report, log, code, elapsed):
    header = f"{tool} exit status: {code}; duration: {elapsed:.2f}s"
    try:
        state = json.loads(report.read_text())
        current, notices = snapshot(tool, state["roots"])
        fresh = [
            name
            for name, signature in current.items()
            if state["before"].get(name) != signature
        ]
        stale = len(current) - len(fresh)
        counts, details, report_notices = read_reports(fresh)
        state.update(
            {
                "fresh_reports": fresh,
                "unchanged_reports_ignored": stale,
                "counts": dict(counts),
                "notices": state["notices"] + notices + report_notices,
            }
        )
        report.write_text(json.dumps(state))
        summary = ", ".join(
            f"{count} {name}" for name, count in counts.items() if name != "reports"
        )
        if fresh and counts["reports"]:
            summary = f"New/changed reports: {summary or 'no test cases'} ({counts['reports']} reports)."
        else:
            summary = "No new/changed standard test reports; no fresh test execution inferred."
        if stale:
            summary += f" Ignored {stale} unchanged reports."
        if code == 0 and counts["failed/error"]:
            details.append(
                "Build exited zero but reports contain failures; do not treat tests as passing."
            )
        if not fresh or state["notices"]:
            details.append("Console excerpt:\n" + log_excerpt(log, 2500))
        console = console_diagnostics(log)
        if "FROM-CACHE" in console or "UP-TO-DATE" in console:
            details.append(
                "Some tasks reused prior outputs; report counts do not establish fresh test execution for those tasks."
            )
        if console:
            details.append("Build/task diagnostics:\n" + console)
        if code != 0:
            # Preserve unrecognized startup/build failures as well as known error patterns.
            details.append("Non-success console excerpt:\n" + log_excerpt(log, 2500))
        details.extend(state["notices"])
        return f"{header}\n{summary}\n{clipped(chr(10).join(details))}".rstrip()
    except (OSError, ValueError, KeyError, TypeError) as error:
        return f"{header}\nResult discovery unavailable ({error}); no test success inferred.\n{log_excerpt(log)}"
