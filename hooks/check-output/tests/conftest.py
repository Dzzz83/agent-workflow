from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def pytest_addoption(parser):
    parser.addoption(
        "--distrobox-container",
        default=None,
        help="Existing shared-home container for real Distrobox unittest checks",
    )
    parser.addoption(
        "--unity-editor",
        default=None,
        help="Actual Unity Editor executable for disposable tests",
    )
    parser.addoption(
        "--unity-package-cache",
        default=None,
        help="Read-only package cache with Unity test framework and NUnit",
    )
    parser.addoption(
        "--dotnet-tools-root",
        default=None,
        help="Disposable .NET home and NuGet package cache for real C# checks",
    )
    parser.addoption(
        "--jvm-tools-root",
        default=None,
        help="Disposable directory containing Maven and Gradle test distributions",
    )
    parser.addoption(
        "--check-tools-bin",
        default=None,
        help="Directory containing isolated Ruff, mypy, and Pyright test executables",
    )
