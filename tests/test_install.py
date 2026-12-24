"""Exercise installation lifecycle in disposable homes; never use live agent files."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import shlex
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bundle_install", ROOT / "scripts/install-codex.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="agent-workflow-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.codex = self.root / "profile with spaces/.codex"
        self.skills = self.root / "profile with spaces/.agents/skills"

    def run_setup(self, action="install", **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return installer.run(action, self.codex, self.skills, **kwargs)

    def hooks(self):
        return json.loads((self.codex / "hooks.json").read_text())

    def legacy_hook_groups(self):
        groups = installer.hook_groups(self.codex, self.codex / "hooks/pytest-output-filter-0123456789abcdef")
        command = shlex.join(["/usr/bin/python3", str(self.codex / "hooks/self-review/hook.py")])
        for event in ("UserPromptSubmit", "Stop"):
            groups[event] = {"hooks": [{"type": "command", "command": command, "timeout": 30}]}
        return groups

    def test_update_retires_review_hooks_and_renames_skill(self):
        checkout = self.root / "legacy checkout"
        for name in ("instructions", "skills", "hooks"):
            shutil.copytree(ROOT / name, checkout / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (checkout / "skills/testing-and-validation").rename(checkout / "skills/project-verification")
        with patch.object(installer, "ROOT", checkout), patch.object(
            installer, "hook_groups", return_value=self.legacy_hook_groups()
        ):
            self.run_setup()
        self.assertEqual(len(self.hooks()["hooks"]["Stop"]), 1)
        self.assertTrue((self.skills / "project-verification/SKILL.md").exists())
        self.assertEqual(self.run_setup("status"), 1)
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.run_setup(dry_run=True)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.run_setup()
        self.assertEqual(self.run_setup("status"), 0)
        self.assertEqual(len(self.hooks()["hooks"]["Stop"]), 1)
        self.assertEqual(self.hooks()["hooks"]["UserPromptSubmit"], [])
        self.assertFalse((self.skills / "project-verification/SKILL.md").exists())
        self.assertTrue((self.skills / "testing-and-validation/SKILL.md").exists())
        self.run_setup("uninstall")
        self.assertEqual(self.hooks()["hooks"]["Stop"], [])

    def test_preexisting_review_hooks_are_restored_on_uninstall(self):
        self.codex.mkdir(parents=True)
        groups = self.legacy_hook_groups()
        review = {event: [groups[event]] for event in ("UserPromptSubmit", "Stop")}
        (self.codex / "hooks.json").write_text(json.dumps({"hooks": review}))
        self.run_setup()
        self.assertEqual(len(self.hooks()["hooks"]["Stop"]), 1)
        self.run_setup("uninstall")
        for event, expected in review.items():
            self.assertEqual(self.hooks()["hooks"][event], expected)

    def test_modified_legacy_review_hook_is_preserved(self):
        groups = self.legacy_hook_groups()
        with patch.object(installer, "hook_groups", return_value=groups):
            self.run_setup()
        document = self.hooks()
        document["hooks"]["Stop"][0]["hooks"][0]["timeout"] = 123
        (self.codex / "hooks.json").write_text(json.dumps(document))
        with self.assertRaisesRegex(RuntimeError, "Managed Stop hook was edited"):
            self.run_setup()
        self.assertEqual(self.hooks(), document)

    def test_reenabled_review_hook_reports_drift_and_requires_reconciliation(self):
        self.run_setup()
        document = self.hooks()
        document["hooks"]["Stop"].append(self.legacy_hook_groups()["Stop"])
        (self.codex / "hooks.json").write_text(json.dumps(document))
        self.assertEqual(self.run_setup("status"), 1)
        with self.assertRaisesRegex(RuntimeError, "Multiple owned Stop hooks"):
            self.run_setup()
        self.assertEqual(self.hooks(), document)

    def test_dry_run_does_not_create_directories(self):
        self.run_setup(dry_run=True)
        self.assertFalse(self.codex.exists())
        self.assertFalse(self.skills.exists())

    def test_fresh_install_status_and_repeated_install(self):
        self.run_setup()
        self.assertEqual(self.run_setup("status"), 0)
        baseline = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.run_setup()
        self.assertEqual(baseline, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        expected_skills = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
        installed_skills = {path.parent.name for path in self.skills.glob("*/SKILL.md")}
        self.assertEqual(installed_skills, expected_skills)
        self.assertEqual((self.codex / "AGENTS.md").read_bytes(), (ROOT / "instructions/AGENTS.md").read_bytes())
        self.assertEqual(len(self.hooks()["hooks"]["PreToolUse"]), 1)
        self.assertEqual(self.hooks()["hooks"]["UserPromptSubmit"], [])
        self.assertEqual(len(self.hooks()["hooks"]["Stop"]), 1)
        self.assertTrue((self.skills / "testing-and-validation/SKILL.md").exists())
        self.assertFalse((self.skills / "project-verification/SKILL.md").exists())

    def test_unrelated_settings_and_hooks_survive_install_and_uninstall(self):
        self.codex.mkdir(parents=True)
        settings = self.codex / "config.toml"
        settings.write_text('model = "existing-choice"\n')
        unrelated = {"hooks": [{"type": "command", "command": "unrelated-command"}]}
        (self.codex / "hooks.json").write_text(json.dumps({"description": "keep", "hooks": {"Stop": [unrelated]}}))
        self.run_setup()
        current = self.hooks()
        later = {"hooks": [{"type": "command", "command": "added-later"}]}
        current["hooks"]["Stop"].append(later)
        (self.codex / "hooks.json").write_text(json.dumps(current))
        self.run_setup()
        self.run_setup("uninstall")
        self.assertEqual(self.hooks()["hooks"]["Stop"], [unrelated, later])
        self.assertEqual(self.hooks()["description"], "keep")
        self.assertEqual(settings.read_text(), 'model = "existing-choice"\n')
        self.assertFalse((self.codex / "AGENTS.md").exists())
        self.assertFalse((self.skills / "debugging/SKILL.md").exists())

    def test_conflicting_instruction_stops_before_any_install(self):
        self.codex.mkdir(parents=True)
        instructions = self.codex / "AGENTS.md"
        instructions.write_text("Existing instructions\n")
        with self.assertRaisesRegex(RuntimeError, "Existing file differs"):
            self.run_setup()
        self.assertEqual(instructions.read_text(), "Existing instructions\n")
        self.assertFalse((self.codex / "hooks.json").exists())
        self.assertFalse(self.skills.exists())

    def test_explicit_replacement_can_restore_original(self):
        self.codex.mkdir(parents=True)
        instructions = self.codex / "AGENTS.md"
        instructions.write_text("Original instructions\n")
        self.run_setup(replace=True)
        self.run_setup("uninstall")
        self.assertEqual(instructions.read_text(), "Original instructions\n")

    def test_local_edits_are_detected_and_preserved(self):
        self.run_setup()
        path = self.skills / "debugging/SKILL.md"
        path.write_text("User edit\n")
        self.assertEqual(self.run_setup("status"), 1)
        for action in ["install", "uninstall"]:
            with self.assertRaisesRegex(RuntimeError, "Managed file was edited"):
                self.run_setup(action)
        self.assertEqual(path.read_text(), "User edit\n")

    def test_source_update_is_detected_and_installed(self):
        self.run_setup()
        checkout = self.root / "new checkout"
        shutil.copytree(ROOT / "instructions", checkout / "instructions")
        shutil.copytree(ROOT / "skills", checkout / "skills")
        shutil.copytree(ROOT / "hooks", checkout / "hooks", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        changed = checkout / "skills/debugging/SKILL.md"
        changed.write_text(changed.read_text() + "\nA deliberate source update.\n")
        with patch.object(installer, "ROOT", checkout):
            self.assertEqual(self.run_setup("status"), 1)
            self.run_setup()
            self.assertEqual(self.run_setup("status"), 0)
        self.assertEqual((self.skills / "debugging/SKILL.md").read_bytes(), changed.read_bytes())

    def test_modified_hook_is_not_replaced_or_removed(self):
        self.run_setup()
        document = self.hooks()
        document["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"] = 123
        (self.codex / "hooks.json").write_text(json.dumps(document))
        for action in ["install", "uninstall"]:
            with self.assertRaisesRegex(RuntimeError, "Managed PreToolUse hook was edited"):
                self.run_setup(action)
        self.assertEqual(self.hooks(), document)

    def test_changed_hook_command_requires_reconciliation(self):
        self.run_setup()
        document = self.hooks()
        document["hooks"]["PreToolUse"][0]["hooks"][0]["command"] = "user-replacement"
        (self.codex / "hooks.json").write_text(json.dumps(document))
        with self.assertRaisesRegex(RuntimeError, "command changed"):
            self.run_setup()
        self.assertEqual(self.hooks(), document)

    def test_hook_definition_source_update_is_reported_and_applied(self):
        self.run_setup()
        build_groups = installer.hook_groups

        def changed_groups(*args):
            groups = build_groups(*args)
            groups["PreToolUse"]["hooks"][0]["timeout"] = 45
            return groups

        with patch.object(installer, "hook_groups", side_effect=changed_groups):
            self.assertEqual(self.run_setup("status"), 1)
            self.run_setup()
            self.assertEqual(self.run_setup("status"), 0)
        self.assertEqual(self.hooks()["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"], 45)

    def test_new_source_file_is_reported_by_status(self):
        self.run_setup()
        checkout = self.root / "new checkout"
        for name in ["instructions", "skills", "hooks"]:
            shutil.copytree(ROOT / name, checkout / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (checkout / "skills/debugging/new-reference.md").write_text("New supporting reference\n")
        with patch.object(installer, "ROOT", checkout):
            self.assertEqual(self.run_setup("status"), 1)
            self.run_setup()
            self.assertEqual(self.run_setup("status"), 0)

    def test_duplicate_filter_registration_is_rejected(self):
        self.run_setup()
        document = self.hooks()
        document["hooks"]["PreToolUse"].append(document["hooks"]["PreToolUse"][0])
        (self.codex / "hooks.json").write_text(json.dumps(document))
        with self.assertRaisesRegex(RuntimeError, "Multiple owned PreToolUse hooks"):
            self.run_setup()

    def test_combined_owned_and_unrelated_handlers_require_reconciliation(self):
        self.run_setup()
        document = self.hooks()
        document["hooks"]["PreToolUse"][0]["hooks"].append({"type": "command", "command": "unrelated"})
        (self.codex / "hooks.json").write_text(json.dumps(document))
        with self.assertRaisesRegex(RuntimeError, "custom group shape"):
            self.run_setup()
        self.assertEqual(self.hooks(), document)

    def test_malformed_registration_does_not_create_managed_files(self):
        self.codex.mkdir(parents=True)
        (self.codex / "hooks.json").write_text('{"hooks": {"Stop": "invalid"}}')
        with self.assertRaisesRegex(RuntimeError, "Invalid Stop hook groups"):
            self.run_setup()
        self.assertFalse((self.codex / "AGENTS.md").exists())

    def test_partial_write_failure_restores_changed_files(self):
        self.codex.mkdir(parents=True)
        original = self.codex / "AGENTS.md"
        original.write_text("Original\n")
        write = installer.atomic_write
        count = 0

        def fail_once(path, content):
            nonlocal count
            count += 1
            if count == 4:
                raise OSError("Simulated storage failure")
            return write(path, content)

        with patch.object(installer, "atomic_write", side_effect=fail_once):
            with self.assertRaisesRegex(OSError, "Simulated storage failure"):
                self.run_setup(replace=True)
        self.assertEqual(original.read_text(), "Original\n")
        self.assertFalse((self.codex / "agent-workflow/install-state.json").exists())
        self.assertFalse((self.codex / "hooks/self-review/hook.py").exists())

    def test_symlinked_managed_directory_is_rejected(self):
        self.skills.mkdir(parents=True)
        external = self.root / "external"
        external.mkdir()
        (self.skills / "debugging").symlink_to(external, target_is_directory=True)
        with self.assertRaisesRegex(RuntimeError, "directory is a symlink"):
            self.run_setup()
        self.assertEqual(list(external.iterdir()), [])

    def test_custom_target_keeps_global_rules_path_correct(self):
        self.run_setup()
        path = self.codex / "hooks/self-review/hook.py"
        custom_spec = importlib.util.spec_from_file_location("installed_review", path)
        module = importlib.util.module_from_spec(custom_spec)
        custom_spec.loader.exec_module(module)
        prompt = module.review_prompt(["docs/ARCHITECTURE.md"], "/project")
        self.assertIn(str(self.codex / "AGENTS.md"), prompt)


if __name__ == "__main__":
    unittest.main(buffer=True)
