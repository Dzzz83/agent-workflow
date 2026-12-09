"""Disposable real C# projects. Never edit a user's application for checks."""

import json
import os
from pathlib import Path


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def environment(tools):
    return {
        **os.environ,
        "DOTNET_CLI_HOME": str(tools / "home"),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false",
        "NUGET_PACKAGES": str(tools / "packages"),
    }


def dotnet(root, framework):
    packages = {
        "xunit": '<PackageReference Include="xunit" Version="2.9.3"/><PackageReference Include="xunit.runner.visualstudio" Version="3.1.4"/>',
        "nunit": '<PackageReference Include="NUnit" Version="4.3.2"/><PackageReference Include="NUnit3TestAdapter" Version="5.0.0"/>',
        "mstest": '<PackageReference Include="MSTest.TestFramework" Version="4.0.1"/><PackageReference Include="MSTest.TestAdapter" Version="4.0.1"/>',
    }
    sdk = "MSTest.Sdk/4.0.1" if framework == "mtp" else "Microsoft.NET.Sdk"
    refs = (
        ""
        if framework == "mtp"
        else '<ItemGroup><PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.14.1"/>'
        + packages[framework]
        + "</ItemGroup>"
    )
    write(
        root,
        "Probe.csproj",
        f'<Project Sdk="{sdk}"><PropertyGroup><TargetFramework>net10.0</TargetFramework><IsPackable>false</IsPackable></PropertyGroup>{refs}</Project>',
    )
    if framework == "mtp":
        write(
            root,
            "global.json",
            json.dumps({"test": {"runner": "Microsoft.Testing.Platform"}}),
        )
    if framework == "xunit":
        header, cls, test, skip, fail = (
            "using Xunit;",
            "",
            "[Fact]",
            '[Fact(Skip="intentional skip")]',
            'Assert.Fail("CSHARP_FAILURE_DETAIL");',
        )
    elif framework == "nunit":
        header, cls, test, skip, fail = (
            "using NUnit.Framework;",
            "",
            "[Test]",
            '[Test, Ignore("intentional skip")]',
            'Assert.Fail("CSHARP_FAILURE_DETAIL");',
        )
    else:
        header, cls, test, skip, fail = (
            "using Microsoft.VisualStudio.TestTools.UnitTesting;",
            "[TestClass]",
            "[TestMethod]",
            '[TestMethod, Ignore("intentional skip")]',
            'Assert.Fail("CSHARP_FAILURE_DETAIL");',
        )
    write(
        root,
        "Probe.cs",
        f"""using System;
{header}
{cls} public class FixtureChecks {{
{test} public void Passing() {{ Console.WriteLine("SUCCESS_CAPTURE_NOISE"); }}
{test} public void Conditional() {{ if (Environment.GetEnvironmentVariable("CSHARP_FAIL") == "1") {{ {fail} }} }}
{skip} public void Skipped() {{ }}
}}
""",
    )


def unity(root, package_cache):
    """Use installed package sources read-only to avoid registry downloads."""
    cache = Path(package_cache)
    packages = {}
    for name in ("com.unity.test-framework", "com.unity.ext.nunit"):
        matches = sorted(cache.glob(name + "@*"))
        if len(matches) != 1:
            raise ValueError(f"Expected one installed {name} package in {cache}")
        packages[name] = "file:" + str(matches[0])
    packages.update(
        {"com.unity.modules.imgui": "1.0.0", "com.unity.modules.jsonserialize": "1.0.0"}
    )
    write(root, "Packages/manifest.json", json.dumps({"dependencies": packages}))
    write(root, "ProjectSettings/ProjectVersion.txt", "m_EditorVersion: 6000.6.0f1\n")
    for platform in ("EditMode", "PlayMode"):
        write(
            root,
            f"Assets/{platform}/Probe.asmdef",
            json.dumps(
                {
                    "name": platform + "Probe",
                    "optionalUnityReferences": ["TestAssemblies"],
                    "includePlatforms": ["Editor"] if platform == "EditMode" else [],
                }
            ),
        )
        write(
            root,
            f"Assets/{platform}/Probe.cs",
            f"""using System;
using NUnit.Framework;
public class {platform}Probe {{
[Test] public void Passing() {{ TestContext.WriteLine("SUCCESS_CAPTURE_NOISE"); }}
[Test] public void Conditional() {{ if (Environment.GetEnvironmentVariable("CSHARP_FAIL") == "1") Assert.Fail("UNITY_FAILURE_DETAIL"); }}
[Test, Ignore("intentional skip")] public void Skipped() {{ }}
}}
""",
        )
