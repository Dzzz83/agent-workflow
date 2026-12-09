"""Render structured pytest results without passing-test progress."""

from collections import Counter
import re
import xml.etree.ElementTree as ET
from output import MAX_DETAILS, clipped, log_tail


def summarize(report, log, code, elapsed):
    header = f"pytest exit status: {code}; duration: {elapsed:.2f}s"
    tail = re.sub(r"\x1b\[[0-9;]*m", "", log_tail(log))
    try:
        if report.stat().st_size > 32 * 1024 * 1024:
            raise ValueError("Results report exceeds 32 MiB")
        tree = ET.parse(report)
        counts = Counter()
        details = []
        for case in tree.iter("testcase"):
            errors = case.findall("failure") + case.findall("error")
            if errors:
                counts["failed/error"] += 1
                name = ".".join(filter(None, [case.get("classname"), case.get("name")]))
                for error in errors:
                    details.append(f"{name}\n{error.text or error.get('message', '')}")
                for tag in ("system-out", "system-err"):
                    if case.findtext(tag):
                        details.append(case.findtext(tag))
            elif case.find("skipped") is not None:
                counts["skipped/expected-failure"] += 1
            else:
                counts["passed"] += 1
        summary = (
            ", ".join(f"{value} {key}" for key, value in sorted(counts.items()))
            or "No test cases reported"
        )
        # Terminal summary carries pytest's more precise xfail/xpass and warning counts.
        lines = [
            line.strip()
            for line in tail.splitlines()
            if re.search(
                r"\b\d+ (passed|failed|skipped|error|warning|xfailed|xpassed)\b", line
            )
        ]
        terminal = lines[-1] if lines else ""
        body = "\n\n".join(details)
        if code != 0 and not details:
            body = (
                "Non-success exit without reported test failures. Diagnostic log tail:\n"
                + tail
            )
        elif "warnings summary" in tail:
            body += "\nWarnings:\n" + tail.split("warnings summary", 1)[1]
        return f"{header}\n{summary}\n{terminal}\n{clipped(body.strip(), MAX_DETAILS)}".rstrip()
    except (OSError, ET.ParseError, ValueError) as error:
        return f"{header}\nResults report unavailable ({error}); no success inferred.\n{clipped(tail, MAX_DETAILS)}"
