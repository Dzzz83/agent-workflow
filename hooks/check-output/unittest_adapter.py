"""Render unittest counts and unsuccessful outcomes, not passing progress rows."""

import json
from output import clipped, log_excerpt


def summarize(report, log, code, elapsed):
    header = f"unittest exit status: {code}; duration: {elapsed:.2f}s"
    try:
        if report.stat().st_size > 32 * 1024 * 1024:
            raise ValueError("Results report exceeds 32 MiB")
        data = json.loads(report.read_text())
        # Validate the report before omitting the original output.
        required = {
            "tests_run",
            "successful",
            "failures",
            "errors",
            "skipped",
            "expected_failures",
            "unexpected_successes",
        }
        if not isinstance(data, dict) or not required <= data.keys():
            raise ValueError("Invalid unittest results")
        if (
            type(data["tests_run"]) is not int
            or type(data["successful"]) is not bool
            or type(data["expected_failures"]) is not int
        ):
            raise ValueError("Invalid unittest counts")
        for key in ("failures", "errors", "skipped"):
            if not isinstance(data[key], list) or any(
                not isinstance(item, list)
                or len(item) != 2
                or not all(isinstance(value, str) for value in item)
                for item in data[key]
            ):
                raise ValueError("Invalid unittest outcomes")
        if not isinstance(data["unexpected_successes"], list) or any(
            not isinstance(value, str) for value in data["unexpected_successes"]
        ):
            raise ValueError("Invalid unexpected successes")
        summary = (
            f"Ran {data['tests_run']} tests; failures={len(data['failures'])}, errors={len(data['errors'])}, "
            f"skipped={len(data['skipped'])}, expected failures={data['expected_failures']}, "
            f"unexpected successes={len(data['unexpected_successes'])}"
        )
        details = [
            f"{name}\n{text}" for name, text in data["failures"] + data["errors"]
        ]
        details.extend(
            f"Unexpected success: {name}" for name in data["unexpected_successes"]
        )
        if data["skipped"]:
            details.extend(
                f"Skipped: {name}: {reason}" for name, reason in data["skipped"]
            )
        if not data["tests_run"]:
            details.append("No tests ran; this does not establish test coverage.")
        if code != 0 and not details:
            details.append("Non-success exit; diagnostic output:\n" + log_excerpt(log))
        if code == 0 and not data["successful"]:
            details.append("Report and exit status disagree; inspect the full log.")
        return f"{header}\n{summary}\n{clipped(chr(10).join(details))}".rstrip()
    except (OSError, ValueError, TypeError, KeyError) as error:
        return f"{header}\nResults report unavailable ({error}); no success inferred.\n{log_excerpt(log)}"
