"""Regression tests for review triggering, scope, and bounded continuation."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import hook
import install


class SelfReviewTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="codex-self-review-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.state = {}

    def run_git(self, *arguments):
        return hook.git(self.root, *arguments)

    def repository(self):
        self.run_git("init", "-q")
        self.run_git("config", "user.email", "test@example.invalid")
        self.run_git("config", "user.name", "Self-review test")
        (self.root / "code.py").write_text("def original():\n    return 1\n")
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "Initial test fixture")

    def event(self, name, **fields):
        return {"hook_event_name": name, "session_id": "test-session",
                "cwd": str(self.root), "turn_id": "test-turn", **fields}

    def start(self, **fields):
        return hook.handle_event(self.event("UserPromptSubmit", prompt="Implement the task", **fields), self.state)

    def stop(self, **fields):
        return hook.handle_event(self.event("Stop", **fields), self.state)

    def test_no_changes_do_not_request_review(self):
        self.repository()
        self.start()
        self.assertEqual(self.stop(), {})

    def test_new_function_requests_same_agent_review(self):
        self.repository()
        self.start()
        (self.root / "code.py").write_text("def function_b():\n    return 2\n")
        result = self.stop()
        self.assertEqual(result["decision"], "block")
        self.assertIn('"code.py"', result["reason"])
        self.assertIn("do not spawn", result["reason"])

    def test_existing_dirty_changes_alone_do_not_trigger(self):
        self.repository()
        (self.root / "code.py").write_text("Existing user edit\n")
        (self.root / "user.txt").write_text("Existing untracked file\n")
        self.start()
        self.assertEqual(self.stop(), {})

    def test_further_edit_of_already_dirty_file_triggers(self):
        self.repository()
        (self.root / "code.py").write_text("Existing user edit\n")
        self.start()
        (self.root / "code.py").write_text("Existing user edit\nTask addition\n")
        self.assertEqual(self.stop()["decision"], "block")

    def test_new_untracked_file_and_deletion_are_detected(self):
        self.repository()
        self.start()
        (self.root / "code.py").unlink()
        (self.root / "new function.py").write_text("pass\n")
        paths = hook.changed_paths(self.state["baseline"], hook.snapshot(self.root))
        self.assertEqual(paths, ["code.py", "new function.py"])

    def test_committed_changes_are_detected_even_with_clean_tree(self):
        self.repository()
        self.start()
        (self.root / "code.py").write_text("def changed():\n    return 2\n")
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "Task fixture change")
        self.assertEqual(self.stop()["decision"], "block")

    def test_committing_existing_user_edits_does_not_trigger(self):
        self.repository()
        (self.root / "code.py").write_text("Existing user edit\n")
        self.start()
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "Commit preexisting fixture")
        self.assertEqual(self.stop(), {})

    def test_staged_changes_trigger(self):
        self.repository()
        self.start()
        (self.root / "code.py").write_text("Task edit\n")
        self.run_git("add", ".")
        self.assertEqual(self.stop()["decision"], "block")

    def test_first_commit_in_unborn_repository_triggers(self):
        self.run_git("init", "-q")
        self.start()
        (self.root / "new.py").write_text("pass\n")
        self.run_git("add", ".")
        self.assertEqual(self.stop()["decision"], "block")

    def test_review_continuation_does_not_loop_after_fixes(self):
        self.start()
        (self.root / "new.py").write_text("Task edit\n")
        result = self.stop()
        hook.handle_event(self.event("UserPromptSubmit", prompt=result["reason"]), self.state)
        (self.root / "new.py").write_text("Reviewed and fixed\n")
        self.assertEqual(self.stop(), {})

    def test_runtime_continuation_flag_prevents_loop(self):
        self.start()
        (self.root / "new.py").write_text("Task edit\n")
        self.assertEqual(self.stop(stop_hook_active=True), {})

    def test_next_real_user_turn_gets_a_new_review(self):
        self.start()
        (self.root / "new.py").write_text("First task\n")
        self.stop()
        self.start()
        (self.root / "new.py").write_text("Second task\n")
        self.assertEqual(self.stop()["decision"], "block")

    def test_non_git_project_and_ignored_build_directory(self):
        (self.root / "code.py").write_text("Existing\n")
        self.start()
        build = self.root / "node_modules"
        build.mkdir()
        (build / "generated.js").write_text("Generated\n")
        self.assertEqual(self.stop(), {})
        (self.root / "code.py").write_text("Task change\n")
        self.assertEqual(self.stop()["decision"], "block")

    def test_git_subdirectory_resolves_repository_root(self):
        self.repository()
        nested = self.root / "nested"
        nested.mkdir()
        self.assertEqual(hook.snapshot(nested)["root"], str(self.root))

    def test_missing_baseline_reports_gap(self):
        result = self.stop()
        self.assertNotIn("decision", result)
        self.assertIn("no turn baseline", result["systemMessage"])

    def test_failed_baseline_does_not_reuse_previous_turn(self):
        self.start()
        with patch.object(hook, "snapshot", side_effect=RuntimeError("Test failure")):
            result = self.start()
        self.assertIn("unavailable", result["systemMessage"])
        self.assertNotIn("baseline", self.state)
        self.assertIn("Test failure", self.stop()["systemMessage"])

    def test_symlink_target_is_not_read(self):
        outside = self.root / "outside"
        outside.mkdir()
        target = outside / "private.txt"
        target.write_text("Private content\n")
        link = self.root / "link"
        link.symlink_to(target)
        self.assertEqual(hook.file_digest(link), "symlink:" + str(target))

    def test_oversized_directory_reports_detection_limit(self):
        (self.root / "code.py").write_text("Content\n")
        with patch.object(hook, "MAX_FILES", 0):
            result = self.start()
        self.assertIn("snapshot limit", result["systemMessage"])

    def test_invalid_input_reports_failure_without_crashing(self):
        result = subprocess.run([sys.executable, str(Path(hook.__file__))], input="not JSON",
                                text=True, capture_output=True, check=True)
        self.assertIn("unavailable", json.loads(result.stdout)["systemMessage"])

    def test_json_protocol_persists_loop_guard_across_processes(self):
        state_temporary = tempfile.TemporaryDirectory(prefix="codex-self-review-state-test-")
        self.addCleanup(state_temporary.cleanup)
        environment = dict(os.environ, TMPDIR=state_temporary.name)

        def invoke(event):
            result = subprocess.run([sys.executable, str(Path(hook.__file__))],
                                    input=json.dumps(event), text=True, capture_output=True,
                                    check=True, env=environment)
            return json.loads(result.stdout)

        self.assertEqual(invoke(self.event("UserPromptSubmit", prompt="Implement")), {})
        (self.root / "code.py").write_text("Task edit\n")
        review = invoke(self.event("Stop"))
        self.assertEqual(review["decision"], "block")
        invoke(self.event("UserPromptSubmit", prompt=review["reason"]))
        (self.root / "code.py").write_text("Review fix\n")
        self.assertEqual(invoke(self.event("Stop")), {})

    def test_install_preserves_unrelated_hooks_and_is_idempotent(self):
        codex_directory = self.root / ".codex"
        codex_directory.mkdir()
        original_hook = {"matcher": "^Bash$", "hooks": [{"type": "command", "command": "existing-check"}]}
        hooks_file = codex_directory / "hooks.json"
        hooks_file.write_text(json.dumps({"hooks": {"PreToolUse": [original_hook]}}))
        agents_file = codex_directory / "AGENTS.md"
        agents_file.write_text("# Existing rules\n\n## Verification\n\n- Existing verification rule.\n")
        with patch.object(install.Path, "home", return_value=self.root):
            install.install()
            first = hooks_file.read_text(), agents_file.read_text()
            install.install()
        self.assertEqual(first, (hooks_file.read_text(), agents_file.read_text()))
        configuration = json.loads(hooks_file.read_text())
        self.assertEqual(configuration["hooks"]["PreToolUse"], [original_hook])
        self.assertEqual(len(configuration["hooks"]["Stop"]), 1)
        self.assertIn("Existing verification rule", agents_file.read_text())
        self.assertFalse((codex_directory / "config.toml").exists())


if __name__ == "__main__":
    unittest.main(buffer=True)
