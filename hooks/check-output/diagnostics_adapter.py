"""Preserve lint/type diagnostics; never infer success from an empty message."""

from output import log_excerpt


def summarize(tool, log, code, elapsed):
    header = f"{tool} exit status: {code}; duration: {elapsed:.2f}s"
    diagnostics = log_excerpt(log).strip()
    if not diagnostics:
        diagnostics = (
            "Check completed without output."
            if code == 0
            else "Non-success exit without diagnostic output; inspect the command and full log."
        )
    return f"{header}\n{diagnostics}"
