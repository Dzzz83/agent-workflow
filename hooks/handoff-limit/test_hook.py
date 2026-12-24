import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("handoff_hook", Path(__file__).with_name("hook.py"))
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class HandoffTests(unittest.TestCase):
    def test_project_resolution_and_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", directory], check=True)
            child = root / "subdirectory"
            child.mkdir()
            event = {"cwd": str(child)}
            self.assertEqual(hook.result(event), {})
            (root / "docs").mkdir()
            path = root / "docs/HANDOFF.md"
            for count in (0, 600, 601):
                path.write_text("word " * count)
                result = hook.result(event)
                if count <= 600:
                    self.assertEqual(result, {})
                else:
                    self.assertEqual(result["decision"], "block")
                    self.assertFalse(hook.result(dict(event, stop_hook_active=True))["continue"])

    def test_non_git_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs/HANDOFF.md").write_text("word " * 601)
            self.assertEqual(hook.result({"cwd": directory})["decision"], "block")

    def test_unreadable_document_warns(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs/HANDOFF.md").mkdir(parents=True)
            self.assertIn("systemMessage", hook.result({"cwd": directory}))
