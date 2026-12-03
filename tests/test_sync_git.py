"""Exercise task-scoped Git synchronization against disposable local remotes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync_git.py"


class SyncGitTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="recipe-sync-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.work = self.root / "work"
        self.remote = self.root / "remote.git"
        self.hooks = self.root / "empty-hooks"
        self.hooks.mkdir()
        # Keep the user's HOME untouched while isolating all Git configuration.
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("GIT_")}
        self.env.update({
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "XDG_CONFIG_HOME": str(self.root / "xdg"),
        })
        self.git("init", "--bare", "--initial-branch=main", str(self.remote), cwd=self.root)
        self.git("init", "--initial-branch=main", str(self.work), cwd=self.root)
        self.configure(self.work)
        self.git("remote", "add", "origin", str(self.remote))

    def git(self, *arguments, cwd=None, check=True):
        result = subprocess.run(
            ["git", *arguments], cwd=cwd or self.work, env=self.env,
            capture_output=True, text=True, timeout=30,
        )
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def configure(self, worktree):
        for key, value in (
            ("user.name", "Sync Test"),
            ("user.email", "sync-test@example.invalid"),
            ("commit.gpgsign", "false"),
            ("core.hooksPath", str(self.hooks)),
        ):
            self.git("config", key, value, cwd=worktree)

    def write(self, name, content, worktree=None):
        path = (worktree or self.work) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def seed(self, files=None):
        for name, content in (files or {"recipe.txt": "original\n"}).items():
            self.write(name, content)
        self.git("add", "--all")
        self.git("commit", "-m", "baseline")
        return self.head()

    def head(self, worktree=None):
        return self.git("rev-parse", "HEAD", cwd=worktree).stdout.strip()

    def remote_head(self):
        return self.git("rev-parse", "refs/heads/main", cwd=self.remote).stdout.strip()

    def sync(self, *arguments, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *arguments], cwd=self.work,
            env=self.env, capture_output=True, text=True, timeout=30,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_initial_commit_push_establishes_upstream(self):
        self.write("recipe.txt", "new recipe\n")
        self.sync("-m", "add recipe", "--", "recipe.txt")

        self.assertEqual(self.head(), self.remote_head())
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "@{upstream}").stdout.strip(),
                         "origin/main")
        self.assertEqual(self.git("rev-list", "--count", "HEAD").stdout.strip(), "1")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_explicit_paths_preserve_unrelated_staged_and_unstaged_changes(self):
        self.seed({
            "task.txt": "original task\n",
            "staged.txt": "original staged\n",
            "unstaged.txt": "original unstaged\n",
        })
        self.write("task.txt", "updated task\n")
        self.write("new [draft].txt", "new task file\n")
        self.write("staged.txt", "another task staged\n")
        self.git("add", "staged.txt")
        self.write("unstaged.txt", "another task unstaged\n")

        self.sync("-m", "update task", "--", "task.txt", "new [draft].txt")

        self.assertEqual(set(self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD")
                             .stdout.splitlines()), {"task.txt", "new [draft].txt"})
        self.assertEqual(self.git("show", "HEAD:staged.txt").stdout, "original staged\n")
        self.assertEqual(self.git("show", "HEAD:unstaged.txt").stdout, "original unstaged\n")
        self.assertEqual(self.git("diff", "--cached", "--name-only").stdout, "staged.txt\n")
        self.assertEqual(self.git("show", ":staged.txt").stdout, "another task staged\n")
        self.assertEqual(self.git("diff", "--name-only").stdout, "unstaged.txt\n")
        self.assertEqual((self.work / "unstaged.txt").read_text(), "another task unstaged\n")
        self.assertEqual(self.head(), self.remote_head())

    def test_unchanged_paths_make_no_empty_commit_and_push_only_retries(self):
        baseline = self.seed()
        self.sync()
        result = self.sync("-m", "nothing changed", "--", "recipe.txt")
        self.assertIn("No changes", result.stdout)
        self.assertEqual(self.head(), baseline)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").stdout.strip(), "1")

        self.write("recipe.txt", "committed locally\n")
        self.git("commit", "-am", "pending local commit")
        pending = self.head()
        self.assertNotEqual(pending, self.remote_head())
        self.sync()
        self.assertEqual(self.head(), pending)
        self.assertEqual(self.remote_head(), pending)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").stdout.strip(), "2")

    def test_rejected_push_preserves_local_commit_and_remote_history(self):
        baseline = self.seed()
        self.sync()
        peer = self.root / "peer"
        self.git("clone", str(self.remote), str(peer), cwd=self.root)
        self.configure(peer)
        self.write("remote-only.txt", "remote advance\n", worktree=peer)
        self.git("add", "remote-only.txt", cwd=peer)
        self.git("commit", "-m", "advance remote", cwd=peer)
        self.git("push", "origin", "main", cwd=peer)
        remote_commit = self.head(peer)

        self.write("recipe.txt", "local task\n")
        result = self.sync("-m", "local task", "--", "recipe.txt", success=False)

        self.assertIn("remains local", result.stderr)
        self.assertNotEqual(self.head(), baseline)
        self.assertNotEqual(self.head(), remote_commit)
        self.assertEqual(self.git("show", "HEAD:recipe.txt").stdout, "local task\n")
        self.assertEqual(self.remote_head(), remote_commit)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_detached_head_refuses_without_staging_or_committing(self):
        baseline = self.seed()
        self.git("checkout", "--detach")
        self.write("recipe.txt", "pending change\n")
        result = self.sync("-m", "must refuse", "--", "recipe.txt", success=False)

        self.assertIn("Detached HEAD", result.stderr)
        self.assertEqual(self.head(), baseline)
        self.assertEqual(self.git("diff", "--cached", "--name-only").stdout, "")
        self.assertEqual((self.work / "recipe.txt").read_text(), "pending change\n")

    def test_conflicted_merge_refuses_without_altering_index(self):
        self.seed()
        self.git("checkout", "-b", "other")
        self.write("recipe.txt", "other branch\n")
        self.git("commit", "-am", "other change")
        self.git("checkout", "main")
        self.write("recipe.txt", "main branch\n")
        self.git("commit", "-am", "main change")
        baseline = self.head()
        merge = self.git("merge", "other", check=False)
        self.assertNotEqual(merge.returncode, 0)
        unmerged = self.git("ls-files", "--unmerged").stdout
        self.assertTrue(unmerged)

        result = self.sync("-m", "must refuse", "--", "recipe.txt", success=False)

        self.assertIn("Unresolved conflicts", result.stderr)
        self.assertEqual(self.head(), baseline)
        self.assertEqual(self.git("ls-files", "--unmerged").stdout, unmerged)

    def test_outside_repository_path_refuses_without_changes(self):
        baseline = self.seed()
        outside = self.root / "outside.txt"
        outside.write_text("outside repository\n", encoding="utf-8")

        result = self.sync("-m", "must refuse", "--", str(outside), success=False)

        self.assertIn("Task paths must be inside", result.stderr)
        self.assertEqual(self.head(), baseline)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")
        self.assertEqual(outside.read_text(), "outside repository\n")


if __name__ == "__main__":
    unittest.main()
