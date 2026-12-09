"""Recognize supported direct invocations without evaluating shell syntax."""

from pathlib import Path
import re


def command_kind(argv):
    if not argv:
        return None
    from csharp_commands import command_kind as csharp_kind

    csharp = csharp_kind(argv)
    if csharp:
        return csharp
    from jvm_commands import command_kind as jvm_kind

    jvm = jvm_kind(argv)
    if jvm:
        return jvm
    executable = Path(argv[0]).name
    if (
        re.fullmatch(r"python(?:3(?:\.\d+)?)?", executable)
        and len(argv) >= 3
        and argv[1] == "-m"
    ):
        tool, args = argv[2], argv[3:]
    else:
        tool, args = executable, argv[1:]
    tool = "pytest" if tool == "py.test" else tool
    if tool not in {"pytest", "unittest", "ruff", "mypy", "pyright"}:
        return None
    if any(arg in {"--help", "-h", "--version", "-V"} for arg in args):
        return None
    if tool == "pytest":
        excluded = {
            "--collect-only",
            "--co",
            "--fixtures",
            "--markers",
            "--pdb",
            "--trace",
            "--capture",
            "--capture=no",
        }
        if any(
            arg in excluded or arg.startswith(("--junit", "--resultlog"))
            for arg in args
        ):
            return None
        if any(re.fullmatch(r"-[A-Za-z]+", arg) and "s" in arg[1:] for arg in args):
            return None
    elif tool == "unittest":
        if executable == "unittest" or any(
            arg == "--catch" or (re.fullmatch(r"-[A-Za-z]+", arg) and "c" in arg[1:])
            for arg in args
        ):
            return None
    elif tool == "ruff":
        # Restrict to the linter; format/fix/watch/patch-producing commands bypass us.
        if not args or args[0] != "check":
            return None
        excluded = {
            "--fix",
            "--fix-only",
            "--unsafe-fixes",
            "--diff",
            "--show-fixes",
            "--watch",
            "-w",
            "--statistics",
            "--show-files",
            "--show-settings",
            "--add-noqa",
            "--exit-zero",
            "-e",
        }
        if any(
            arg.split("=", 1)[0]
            in excluded | {"--output-format", "--output-file", "-o"}
            for arg in args[1:]
        ):
            return None
        if any(
            arg.startswith("-o")
            or (
                re.fullmatch(r"-[A-Za-z]+", arg)
                and any(flag in arg[1:] for flag in "we")
            )
            for arg in args[1:]
        ):
            return None
    elif tool == "mypy":
        if any(
            arg.split("=", 1)[0]
            in {"--output", "-O", "--install-types", "--non-interactive", "--junit-xml"}
            or (arg.startswith("-O") and len(arg) > 2)
            or arg.startswith(
                (
                    "--html-report",
                    "--xml-report",
                    "--txt-report",
                    "--linecount-report",
                    "--linecoverage-report",
                    "--lineprecision-report",
                    "--any-exprs-report",
                    "--cobertura-xml-report",
                    "--xslt",
                )
            )
            for arg in args
        ):
            return None
    elif tool == "pyright":
        if any(
            arg.split("=", 1)[0]
            in {"--watch", "-w", "--outputjson", "--createstub", "--verifytypes"}
            for arg in args
        ):
            return None
    return tool


def prepare(tool, argv, folder):
    if tool in {"dotnet-test", "dotnet-build", "unity-test"}:
        from csharp_adapter import prepare as csharp_prepare

        return csharp_prepare(tool, argv, folder)
    if tool in {"maven", "gradle"}:
        from jvm_adapter import prepare as jvm_prepare

        return jvm_prepare(tool, argv, folder)
    if tool == "pytest":
        split = argv.index("--") if "--" in argv else len(argv)
        options = [
            f"--junitxml={folder / 'results.xml'}",
            "-o",
            "junit_logging=all",
            "-o",
            "junit_log_passing_tests=false",
        ]
        return argv[:split] + options + argv[split:], folder / "results.xml"
    if tool == "unittest":
        bridge = Path(__file__).resolve().with_name("unittest_bridge.py")
        return [
            argv[0],
            str(bridge),
            str(folder / "results.json"),
            *argv[3:],
        ], folder / "results.json"
    return argv, None


def summarize(tool, report, log, code, elapsed):
    if tool in {"dotnet-test", "dotnet-build", "unity-test"}:
        from csharp_adapter import summarize as csharp_summary

        return csharp_summary(tool, report, log, code, elapsed)
    if tool in {"maven", "gradle"}:
        from jvm_adapter import summarize as jvm_summary

        return jvm_summary(tool, report, log, code, elapsed)
    if tool == "pytest":
        from pytest_adapter import summarize as pytest_summary

        return pytest_summary(report, log, code, elapsed)
    if tool == "unittest":
        from unittest_adapter import summarize as unittest_summary

        return unittest_summary(report, log, code, elapsed)
    from diagnostics_adapter import summarize as diagnostic_summary

    return diagnostic_summary(tool, log, code, elapsed)
