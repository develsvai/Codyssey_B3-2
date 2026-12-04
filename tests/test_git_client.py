import subprocess
import tempfile
import unittest
from pathlib import Path

from gitgen.errors import GitCommandError
from gitgen.infrastructure.git_client import GitClient


class GitClientTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="gitgen-test-")
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.client = GitClient(self.root)

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, capture_output=True, check=True,
        ).stdout

    def seed(self):
        (self.root / "app.py").write_text("value = 1\n")
        self.git("add", "app.py")
        self.git("commit", "-qm", "initial")

    def test_empty_and_clean_repository(self):
        self.assertEqual(self.client.collect_changes().files, ())
        self.seed()
        self.assertEqual(self.client.collect_changes().files, ())

    def test_unborn_staged_file(self):
        (self.root / "new.py").write_text("print('new')\n")
        self.git("add", "new.py")
        changes = self.client.collect_changes()
        self.assertEqual(changes.source, "staged")
        self.assertIn("+print('new')", changes.diff)

    def test_staged_content_wins_over_later_edits_and_untracked(self):
        self.seed()
        (self.root / "app.py").write_text("value = 2\n")
        self.git("add", "app.py")
        (self.root / "app.py").write_text("value = 3\n")
        (self.root / "untracked.py").write_text("not selected\n")
        changes = self.client.collect_changes()
        self.assertEqual(changes.files, ("app.py",))
        self.assertIn("+value = 2", changes.diff)
        self.assertNotIn("value = 3", changes.diff)

    def test_working_changes_include_new_files_and_literal_paths(self):
        self.seed()
        (self.root / "app.py").write_text("value = 4\n")
        name = "새 파일[1].py"
        (self.root / name).write_text("new_value = 5\n")
        changes = self.client.collect_changes()
        self.assertEqual(set(changes.files), {"app.py", name})
        self.assertIn("+new_value = 5", changes.diff)
        self.assertEqual(changes.source, "working")

    def test_staged_rename_has_both_paths(self):
        self.seed()
        self.git("mv", "app.py", "renamed.py")
        changes = self.client.collect_changes()
        self.assertEqual(set(changes.files), {"app.py", "renamed.py"})
        self.assertIn("-value = 1", changes.diff)
        self.assertIn("+value = 1", changes.diff)

    def test_deleted_and_binary_files(self):
        self.seed()
        (self.root / "app.py").unlink()
        (self.root / "asset.bin").write_bytes(b"\0\1\2")
        changes = self.client.collect_changes()
        self.assertEqual(set(changes.files), {"app.py", "asset.bin"})
        self.assertIn("-value = 1", changes.diff)
        self.assertNotIn("\0", changes.diff)

    def test_nested_directory_is_rejected(self):
        sub = self.root / "src"
        sub.mkdir()
        with self.assertRaises(GitCommandError):
            GitClient(sub).collect_changes()

    def test_unmerged_index_is_rejected(self):
        self.seed()
        self.git("checkout", "-qb", "other")
        (self.root / "app.py").write_text("value = 2\n")
        self.git("commit", "-qam", "other change")
        self.git("checkout", "-q", "-")
        (self.root / "app.py").write_text("value = 3\n")
        self.git("commit", "-qam", "conflicting change")
        subprocess.run(["git", "merge", "other"], cwd=self.root, capture_output=True)
        with self.assertRaisesRegex(GitCommandError, "충돌"):
            self.client.collect_changes()
