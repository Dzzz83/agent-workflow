"""Snapshot standard JVM XML reports and read only new or changed results."""

from collections import Counter
import os
from pathlib import Path
import xml.etree.ElementTree as ET
from output import clipped

MAX_REPORTS = 2000
MAX_DIRECTORIES = 20000
SKIP = {
    ".git",
    ".gradle",
    ".idea",
    ".venv",
    "venv",
    "node_modules",
    ".m2",
    "__pycache__",
}


def snapshot(tool, roots):
    reports, notices = {}, []
    visited = set()
    for root in roots:
        for directory, children, _ in os.walk(root, followlinks=False):
            path = Path(directory)
            if path in visited:
                children[:] = []
                continue
            visited.add(path)
            if len(visited) > MAX_DIRECTORIES:
                return reports, [
                    *notices,
                    "Report search capped; results may be incomplete.",
                ]
            candidates = []
            if tool == "maven" and "target" in children:
                for name in ("surefire-reports", "failsafe-reports"):
                    candidates.extend((path / "target" / name).glob("TEST-*.xml"))
            if tool == "gradle" and "build" in children:
                candidates.extend(
                    (path / "build" / "test-results").glob("*/TEST-*.xml")
                )
            children[:] = [
                name
                for name in children
                if name not in SKIP | {"target", "build"}
                and not (path / name).is_symlink()
            ]
            for report in candidates:
                if report.is_symlink():
                    continue
                try:
                    info = report.stat()
                    # ctime catches rewrites/restores whose old mtime was preserved.
                    reports[str(report.resolve())] = [
                        info.st_mtime_ns,
                        info.st_ctime_ns,
                        info.st_size,
                        info.st_ino,
                    ]
                except OSError as error:
                    notices.append(f"Cannot inspect report {report}: {error}")
                if len(reports) >= MAX_REPORTS:
                    return reports, [
                        *notices,
                        "Report count capped; results may be incomplete.",
                    ]
    return reports, notices


def add_detail(details, text):
    details.append(clipped(text))
    if sum(len(item) for item in details) > 13000:
        details[:] = [clipped("\n".join(details), 12000)]


def read_reports(paths):
    counts, details, notices = Counter(), [], []
    for filename in paths:
        path = Path(filename)
        file_counts, file_details = Counter(), []
        try:
            if path.stat().st_size > 32 * 1024 * 1024:
                raise ValueError("Report exceeds 32 MiB")
            root = ET.parse(path).getroot()
            if root.tag not in {"testsuite", "testsuites"}:
                raise ValueError("Unrecognized JUnit XML root")
            for suite in root.iter("testsuite"):
                cases = suite.findall("testcase")
                suite_failed = False
                for case in cases:
                    errors = case.findall("failure") + case.findall("error")
                    name = ".".join(
                        filter(None, [case.get("classname"), case.get("name")])
                    )
                    if errors:
                        suite_failed = True
                        file_counts["failed/error"] += 1
                        for error in errors:
                            add_detail(
                                file_details,
                                f"{filename}: {name}\n{error.text or error.get('message', '')}",
                            )
                        for tag in ("system-out", "system-err"):
                            if case.findtext(tag):
                                add_detail(file_details, case.findtext(tag))
                    elif case.find("skipped") is not None:
                        file_counts["skipped"] += 1
                    else:
                        file_counts["passed"] += 1
                    retries = (
                        case.findall("flakyFailure")
                        + case.findall("flakyError")
                        + case.findall("rerunFailure")
                        + case.findall("rerunError")
                    )
                    if retries:
                        file_counts["retried/flaky cases"] += 1
                        add_detail(
                            file_details,
                            f"Retried/flaky: {name}\n"
                            + "\n".join(
                                error.text or error.get("message", "")
                                for error in retries
                            ),
                        )
                if suite_failed:
                    for tag in ("system-out", "system-err"):
                        if suite.findtext(tag):
                            add_detail(
                                file_details,
                                "Failing suite output (may include other cases):\n"
                                + suite.findtext(tag),
                            )
                declared = suite.get("tests")
                if declared and int(declared) != len(cases):
                    notices.append(
                        f"Report case count differs from declared total: {filename}"
                    )
            counts.update(file_counts)
            for text in file_details:
                add_detail(details, text)
            counts["reports"] += 1
        except (OSError, ET.ParseError, ValueError) as error:
            notices.append(f"Report unavailable or malformed ({filename}): {error}")
    return counts, details, notices
