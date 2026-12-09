"""Fresh TRX and Unity NUnit results, without successful-test output."""

from collections import Counter
import os
from pathlib import Path
import xml.etree.ElementTree as ET

from output import clipped

MAX_REPORT = 32 * 1024 * 1024


def signature(path):
    try:
        if path.is_symlink() or not path.is_file():
            return None
        s = path.stat()
        return [s.st_mtime_ns, s.st_ctime_ns, s.st_size, s.st_ino]
    except OSError:
        return None


def snapshot(roots, explicit_files=(), explicit_dirs=()):
    reports = {}
    notices = []
    for name in explicit_files:
        stamp = signature(Path(name))
        if stamp:
            reports[name] = stamp
    visited = 0
    try:
        for root in dict.fromkeys([*roots, *explicit_dirs]):
            explicit = root in explicit_dirs
            for directory, dirs, files in os.walk(root, followlinks=False):
                visited += 1
                dirs[:] = sorted(
                    d
                    for d in dirs
                    if d
                    not in {
                        ".git",
                        ".gradle",
                        "node_modules",
                        "obj",
                        "Library",
                        "Temp",
                        ".venv",
                        "venv",
                        "Packages",
                    }
                    and not Path(directory, d).is_symlink()
                )
                if visited > 20000 or len(reports) >= 2000:
                    notices.append(
                        "Report search limit reached; discovery is incomplete."
                    )
                    return reports, notices
                if explicit or "TestResults" in Path(directory).parts:
                    for name in sorted(files):
                        if name.endswith(".trx"):
                            path = Path(directory, name)
                            stamp = signature(path)
                            if stamp:
                                reports[str(path)] = stamp
    except OSError as error:
        notices.append(f"Report discovery error: {error}")
    return reports, notices


def read_report(path, unity=False):
    path = Path(path)
    if path.stat().st_size > MAX_REPORT:
        raise ValueError("report exceeds 32 MiB")
    data = path.read_bytes()
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("DTD/entity declarations are unsupported")
    root = ET.fromstring(data)
    for item in root.iter():
        item.tag = item.tag.rsplit("}", 1)[-1]
    if root.tag != ("test-run" if unity else "TestRun"):
        raise ValueError("unrecognized report schema")
    counts = Counter()
    details = ""
    cases = list(root.iter("test-case" if unity else "UnitTestResult"))
    for case in cases:
        outcome = case.get("result" if unity else "outcome", "Unknown")
        key = {
            "Passed": "passed",
            "Failed": "failed/error",
            "Error": "failed/error",
            "Timeout": "failed/error",
            "Aborted": "failed/error",
            "NotRunnable": "failed/error",
            "Skipped": "skipped",
            "NotExecuted": "skipped",
            "Inconclusive": "inconclusive",
        }.get(outcome, "other")
        counts[key] += 1
        if key != "passed":
            name = (
                case.get("fullname")
                or case.get("testName")
                or case.get("name", "unnamed")
            )
            # Passing output is omitted; failure messages and stack traces stay together.
            text = "\n".join(case.itertext()).strip()
            if len(details) < 7000:
                details += clipped(f"{outcome}: {name}\n{text}\n", 6500) + "\n"
    if unity:
        suite_errors = 0
        for suite in [root, *root.iter("test-suite")]:
            failure = suite.find("failure")
            if failure is not None and len(details) < 7000:
                details += (
                    clipped("Suite/run failure: " + "\n".join(failure.itertext()))
                    + "\n"
                )
                suite_errors += 1
        declared = int(root.get("total", str(len(cases))))
        failed = int(root.get("failed", "0"))
        if suite_errors and not counts["failed/error"]:
            failed = max(failed, 1)
    else:
        summary = root.find("ResultSummary")
        if summary is not None:
            counters = summary.find("Counters")
            declared = (
                int(counters.get("total", str(len(cases))))
                if counters is not None
                else len(cases)
            )
            failed = int(counters.get("failed", "0")) if counters is not None else 0
            # Run-level errors/aborts may have no individual failed test.
            # Summary StdOut aggregates successful tests in some adapters.
            # Read run errors specifically, never that aggregate output.
            for node in [*summary.iter("ErrorInfo"), *summary.iter("RunInfo")]:
                if node.tag == "RunInfo" and node.get("outcome") not in {
                    "Error",
                    "Warning",
                }:
                    continue
                if len(details) < 7000:
                    details += (
                        clipped("Run diagnostics: " + "\n".join(node.itertext())) + "\n"
                    )
            if summary.get("outcome") not in {None, "Completed", "Passed"}:
                details += "Run outcome: " + summary.get("outcome") + "\n"
                if not counts["failed/error"]:
                    failed = max(failed, 1)
        else:
            declared, failed = len(cases), 0
    notices = []
    if declared != len(cases):
        notices.append(
            f"Report declares {declared} cases but contains {len(cases)} results; counts may be incomplete."
        )
    if failed > counts["failed/error"]:
        counts["run/suite failures"] += failed - counts["failed/error"]
    if not cases:
        notices.append("Report contains no test case results; no tests proved passing.")
    return counts, details, notices
