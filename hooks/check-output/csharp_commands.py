"""Recognize direct .NET checks and Editor-hosted Unity tests conservatively."""

from pathlib import Path


def option(args, name):
    """Last explicit value, with the command line's original spelling preserved."""
    value = None
    for index, arg in enumerate(args):
        if arg.lower() == name.lower() and index + 1 < len(args):
            value = args[index + 1]
        elif arg.lower().startswith(name.lower() + "="):
            value = arg.split("=", 1)[1]
    return value


def command_kind(argv):
    if not argv:
        return None
    executable = Path(argv[0]).name
    args = argv[1:]
    if executable == "dotnet" and args[:1] in (["test"], ["build"]):
        # Interactive, discovery, and explicitly diagnostic output remain untouched.
        if any(
            arg.split("=", 1)[0].lower()
            in {
                "--help",
                "-h",
                "-?",
                "--list-tests",
                "-t",
                "--list-tests-tree",
                "--list-tests-flat",
                "--list-extensions",
                "--info",
                "--diag",
                "-d",
                "--interactive",
                "--debug",
                "--debugger",
                "--diagnostic",
            }
            or arg.lower().startswith(("-bl", "/bl", "-binarylogger", "/binarylogger"))
            for arg in args[1:]
        ):
            return None
        return "dotnet-" + args[0]
    if executable not in {"Unity", "Unity.exe"}:
        return None
    flags = {arg.lower() for arg in args}
    if not {"-batchmode", "-runtests", "-projectpath"} <= flags:
        return None
    if flags & {
        "-quit",
        "-executemethod",
        "-createproject",
        "-manuallicensefile",
        "-returnlicense",
        "-serial",
        "-username",
        "-password",
        "-editortestsresultfile",
        "-help",
        "--help",
    }:
        return None
    platform = option(args, "-testPlatform") or "EditMode"
    if platform.lower() not in {"editmode", "playmode"}:
        return None  # Built-player/device tests need separate validation.
    if not option(args, "-projectPath"):
        return None
    for name in ("-projectPath", "-testResults", "-testPlatform", "-logFile"):
        if name.lower() not in flags:
            continue
        value = option(args, name)
        if not value or (
            value.startswith("-") and not (name == "-logFile" and value == "-")
        ):
            return None
    # Unity initializes Editor logging before opening the project. Only absolute
    # explicit log paths have been validated across working directories.
    editor_log = option(args, "-logFile")
    if editor_log and editor_log != "-" and not Path(editor_log).is_absolute():
        return None
    return "unity-test"
