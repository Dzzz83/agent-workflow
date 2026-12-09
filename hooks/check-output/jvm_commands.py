"""Conservative recognition of Maven phases and Gradle JVM tasks."""

from pathlib import Path
import re


def command_kind(argv):
    name = Path(argv[0]).name
    if name in {"mvn", "mvnw"}:
        return "maven" if supported_maven(argv[1:]) else None
    if name in {"gradle", "gradlew"}:
        return "gradle" if supported_gradle(argv[1:]) else None
    return None


def tasks(args, value_options, flag_options):
    result = []
    index = 0
    while index < len(args):
        arg = args[index]
        option = arg.split("=", 1)[0]
        if option in value_options:
            if "=" not in arg:
                index += 1
                if index == len(args):
                    return None
        elif arg.startswith(("-D", "-P")) and len(arg) > 2:
            pass
        elif arg in flag_options:
            pass
        elif arg.startswith("-"):
            return None
        else:
            result.append(arg)
        index += 1
    return result


def supported_maven(args):
    if any("debug" in arg.lower() or arg in {"-l", "--log-file"} for arg in args):
        return False
    goals = tasks(
        args,
        {
            "-f",
            "--file",
            "-pl",
            "--projects",
            "-P",
            "--activate-profiles",
            "-s",
            "--settings",
            "-gs",
            "--global-settings",
            "-T",
            "--threads",
            "-rf",
            "--resume-from",
        },
        {
            "-B",
            "--batch-mode",
            "-q",
            "--quiet",
            "-e",
            "--errors",
            "-o",
            "--offline",
            "-U",
            "--update-snapshots",
            "-am",
            "--also-make",
            "-amd",
            "--also-make-dependents",
            "-fae",
            "--fail-at-end",
            "-ff",
            "--fail-fast",
            "-fn",
            "--fail-never",
            "-ntp",
            "--no-transfer-progress",
            "-N",
            "--non-recursive",
        },
    )
    supported = {
        "clean",
        "validate",
        "compile",
        "test-compile",
        "test",
        "package",
        "verify",
        "surefire:test",
        "failsafe:integration-test",
        "failsafe:verify",
    }
    return (
        bool(goals)
        and all(goal in supported for goal in goals)
        and any(goal not in {"clean", "validate"} for goal in goals)
    )


def supported_gradle(args):
    if any(
        arg.split("=", 1)[0]
        in {
            "-t",
            "--continuous",
            "-m",
            "--dry-run",
            "--scan",
            "--debug-jvm",
            "--include-build",
            "--write-locks",
            "--write-verification-metadata",
        }
        or "continuous=true" in arg
        or "debug=true" in arg
        for arg in args
    ):
        return False
    requested = tasks(
        args,
        {
            "-p",
            "--project-dir",
            "--tests",
            "-x",
            "--exclude-task",
            "-g",
            "--gradle-user-home",
            "--console",
            "--max-workers",
            "--warning-mode",
            "--project-prop",
            "--system-prop",
        },
        {
            "--no-daemon",
            "--daemon",
            "--offline",
            "--rerun-tasks",
            "--continue",
            "--parallel",
            "--no-parallel",
            "--build-cache",
            "--no-build-cache",
            "--configuration-cache",
            "--no-configuration-cache",
            "--refresh-dependencies",
            "-q",
            "--quiet",
            "-i",
            "--info",
            "-s",
            "--stacktrace",
            "-S",
            "--full-stacktrace",
        },
    )
    if not requested:
        return False
    common = {
        "clean",
        "test",
        "check",
        "build",
        "integrationTest",
        "jvmTest",
        "compileJava",
        "compileTestJava",
        "compileKotlin",
        "compileTestKotlin",
    }
    names = [task.rsplit(":", 1)[-1] for task in requested]
    return any(name != "clean" for name in names) and all(
        name in common
        or re.fullmatch(r"test[A-Z][A-Za-z0-9]*UnitTest", name)
        or re.fullmatch(r"compile[A-Z][A-Za-z0-9]*(?:Kotlin|JavaWithJavac)", name)
        for name in names
    )


def project_roots(tool, argv, cwd):
    """Resolve explicit project paths without launching a second build command."""
    base = Path(cwd).resolve()
    root = base
    options = {"-f", "--file"} if tool == "maven" else {"-p", "--project-dir"}
    for index, arg in enumerate(argv[1:], 1):
        key, separator, value = arg.partition("=")
        if key in options:
            value = value if separator else argv[index + 1]
            path = (base / value).resolve()
            root = (
                path.parent
                if tool == "maven" and (path.suffix == ".xml" or path.is_file())
                else path
            )
    roots = {root}
    if tool == "maven":
        import xml.etree.ElementTree as ET

        pending = [root]
        while pending and len(roots) < 200:
            parent = pending.pop()
            try:
                pom = ET.parse(parent / "pom.xml")
                for module in pom.findall("{*}modules/{*}module"):
                    if module.text and "${" not in module.text:
                        child = (parent / module.text.strip()).resolve()
                        if child not in roots:
                            roots.add(child)
                            pending.append(child)
            except (OSError, ET.ParseError):
                pass  # A broken POM is diagnosed by Maven itself.
    return sorted(str(path) for path in roots)
