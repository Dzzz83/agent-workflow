"""Small real build projects, created only in disposable test directories."""

import os
from pathlib import Path
import shutil


def java_home():
    options = [
        os.environ.get("JVM_TEST_JAVA_HOME"),
        os.environ.get("JAVA_HOME"),
        "/opt/android-studio/jbr",
    ]
    javac = shutil.which("javac")
    if javac:
        options.append(str(Path(javac).resolve().parents[1]))
    for path in options:
        if path and (Path(path) / "bin" / "javac").exists():
            return str(Path(path).resolve())
    raise RuntimeError(
        "Set JVM_TEST_JAVA_HOME to a JDK compatible with the fixture Gradle distribution"
    )


def write(root, filename, text):
    path = root / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def launchers(root, tools):
    """Fixture wrappers select the test JDK/distribution, without global installs."""
    import shlex

    for name, binary in (
        ("mvnw", tools / "apache-maven-3.9.11/bin/mvn"),
        ("gradlew", tools / "gradle-9.1.0/bin/gradle"),
    ):
        path = root / name
        path.write_text(
            "#!/bin/sh\nexport JAVA_HOME="
            + shlex.quote(java_home())
            + "\n"
            + "exec "
            + shlex.quote(str(binary))
            + ' "$@"\n'
        )
        path.chmod(0o700)


def maven(root, tools):
    launchers(root, tools)
    write(
        root,
        "pom.xml",
        """<project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion><groupId>filter.probe</groupId><artifactId>parent</artifactId><version>1</version><packaging>pom</packaging>
      <modules><module>app</module><module>library</module></modules>
      <properties><maven.compiler.release>17</maven.compiler.release><project.build.sourceEncoding>UTF-8</project.build.sourceEncoding></properties>
      <dependencies><dependency><groupId>junit</groupId><artifactId>junit</artifactId><version>4.13.2</version><scope>test</scope></dependency></dependencies>
      <build><plugins>
        <plugin><artifactId>maven-compiler-plugin</artifactId><version>3.14.1</version></plugin>
        <plugin><artifactId>maven-surefire-plugin</artifactId><version>3.5.4</version></plugin>
        <plugin><artifactId>maven-failsafe-plugin</artifactId><version>3.5.4</version><executions><execution><goals><goal>integration-test</goal><goal>verify</goal></goals></execution></executions></plugin>
      </plugins></build>
    </project>""",
    )
    for module in ("app", "library"):
        write(
            root,
            f"{module}/pom.xml",
            f"""<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion><parent><groupId>filter.probe</groupId><artifactId>parent</artifactId><version>1</version></parent><artifactId>{module}</artifactId></project>""",
        )
    write(
        root,
        "app/src/test/java/SampleTest.java",
        """import org.junit.Test;
import static org.junit.Assert.*;
public class SampleTest {
 @Test public void passing() { System.out.println("PASSING_BUILD_NOISE"); }
 @Test public void conditional() { System.out.println("FAILURE_BUILD_DETAIL"); assertFalse("UNIT_PROBE_FAILURE", Boolean.getBoolean("probe.fail")); }
}""",
    )
    write(
        root,
        "app/src/test/java/IntegrationIT.java",
        """import org.junit.Test;
import static org.junit.Assert.*;
public class IntegrationIT {
 @Test public void integration() { assertFalse("INTEGRATION_PROBE_FAILURE", Boolean.getBoolean("probe.it.fail")); }
}""",
    )
    write(
        root,
        "library/src/test/java/LibraryTest.java",
        """import org.junit.Test;
public class LibraryTest { @Test public void passing() {} }""",
    )


def gradle(root, tools):
    launchers(root, tools)
    write(
        root,
        "settings.gradle",
        "pluginManagement { repositories { mavenCentral(); gradlePluginPortal() } }\nrootProject.name='check-probe'\ninclude 'app', 'library'\n",
    )
    write(
        root,
        "build.gradle",
        """plugins { id 'org.jetbrains.kotlin.jvm' version '2.2.20' apply false }
allprojects { repositories { mavenCentral() } }
subprojects {
 apply plugin: 'java'
 java { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
 dependencies { testImplementation 'junit:junit:4.13.2' }
 tasks.withType(Test).configureEach {
  useJUnit()
  systemProperty 'probe.fail', project.findProperty('probeFail') ?: 'false'
  testLogging.showStandardStreams = true
 }
}
""",
    )
    write(
        root,
        "app/build.gradle",
        """apply plugin: 'org.jetbrains.kotlin.jvm'
kotlin { compilerOptions { jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17 } }
tasks.register('testDebugUnitTest', Test) {
 testClassesDirs = sourceSets.test.output.classesDirs
 classpath = sourceSets.test.runtimeClasspath
}
""",
    )
    write(root, "library/build.gradle", "// Java-only second module\n")
    write(root, "app/src/main/kotlin/Calc.kt", "class Calc { fun value(): Int = 42 }\n")
    write(
        root,
        "app/src/test/java/SampleTest.java",
        """import org.junit.Test;
import static org.junit.Assert.*;
public class SampleTest {
 @Test public void passing() { assertEquals(42, new Calc().value()); System.out.println("PASSING_BUILD_NOISE"); }
 @Test public void conditional() { System.out.println("FAILURE_BUILD_DETAIL"); assertFalse("UNIT_PROBE_FAILURE", Boolean.getBoolean("probe.fail")); }
}""",
    )
    write(
        root,
        "library/src/test/java/LibraryTest.java",
        """import org.junit.Test;
public class LibraryTest { @Test public void passing() {} }""",
    )


def environment(tools):
    import os

    return {
        **os.environ,
        "JAVA_HOME": java_home(),
        "GRADLE_USER_HOME": str(tools / "gradle-home"),
    }


def build_command(tool, tools, *args):
    if tool == "maven":
        return ["./mvnw", "-B", "-ntp", f"-Dmaven.repo.local={tools / 'm2'}", *args]
    return ["./gradlew", "--no-daemon", "--max-workers=2", "--console=plain", *args]
