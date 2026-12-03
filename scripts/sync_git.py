#!/usr/bin/env python3
"""Commit explicit, reviewed task paths and push; with no arguments, retry push."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


class SyncError(Exception):
    pass


def safe_output(value):
    # Git may include a remote URL in an error; do not echo embedded credentials.
    value = re.sub(r"(https?://)[^/\s@]+@", r"\1[redacted]@", value)
    return re.sub(r"([?&](?:token|access_token|password|sign)=)[^&\s]+", r"\1[redacted]", value, flags=re.I)


def git(*args, cwd=None, allow_failure=False):
    try:
        result = subprocess.run(
            ["git", "--literal-pathspecs", *args], cwd=cwd,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
            capture_output=True, text=True, timeout=300,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise SyncError(f"Git could not finish: {type(error).__name__}") from error
    if result.returncode and not allow_failure:
        raise SyncError(safe_output(result.stderr.strip() or result.stdout.strip() or "Git failed"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-m", "--message", help="Commit message for the supplied task paths")
    parser.add_argument("paths", nargs="*", help="Reviewed files/directories, relative to the current directory")
    args = parser.parse_args()
    if bool(args.paths) != bool(args.message and args.message.strip()):
        parser.error("Supply both -m MESSAGE and task paths, or no arguments to push existing commits")

    root = Path(git("rev-parse", "--show-toplevel").stdout.strip()).resolve()
    branch = git("symbolic-ref", "--quiet", "--short", "HEAD", cwd=root, allow_failure=True).stdout.strip()
    if not branch:
        raise SyncError("Detached HEAD: switch to a branch before syncing")
    if git("ls-files", "--unmerged", cwd=root).stdout:
        raise SyncError("Unresolved conflicts: finish resolving them before syncing")
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply"):
        marker_path = Path(git("rev-parse", "--git-path", marker, cwd=root).stdout.strip())
        if not marker_path.is_absolute():
            marker_path = root / marker_path
        if marker_path.exists():
            raise SyncError("A merge/rebase/cherry-pick/revert is in progress; finish it before syncing")

    remote = git("config", "--get", f"branch.{branch}.remote", cwd=root, allow_failure=True).stdout.strip()
    target = git("config", "--get", f"branch.{branch}.merge", cwd=root, allow_failure=True).stdout.strip()
    set_upstream = not remote and not target
    if set_upstream:
        remote, target = "origin", f"refs/heads/{branch}"
    if remote not in git("remote", cwd=root).stdout.splitlines() or not target.startswith("refs/heads/"):
        raise SyncError("Configure a named remote/upstream, or add origin for the first push")
    # Refuse configurations which would broaden this operation to all branches.
    mirror = git("config", "--bool", "--get", f"remote.{remote}.mirror", cwd=root, allow_failure=True).stdout.strip()
    if mirror == "true":
        raise SyncError("Mirror remotes are not supported; use a normal branch remote")

    paths = []
    for raw in args.paths:
        path = Path(os.path.abspath(raw))
        if not path.is_relative_to(root) or ".git" in path.relative_to(root).parts:
            raise SyncError("Task paths must be inside the working tree, outside .git")
        paths.append(path.relative_to(root).as_posix())
    if paths:
        git("add", "--all", "--", *paths, cwd=root)
        changed = git("diff", "--cached", "--quiet", "--", *paths, cwd=root, allow_failure=True)
        if changed.returncode not in (0, 1):
            raise SyncError(safe_output(changed.stderr.strip() or "Could not inspect staged changes"))
        if changed.returncode == 1:
            # --only excludes unrelated files already staged by another task.
            git("commit", "--only", "-m", args.message, "--", *paths, cwd=root)
            print(f"Committed: {git('rev-parse', '--short', 'HEAD', cwd=root).stdout.strip()}", flush=True)
        else:
            print("No changes in the supplied paths; checking push.", flush=True)

    commit = git("rev-parse", "--verify", "HEAD", cwd=root).stdout.strip()
    command = ["-c", "push.followTags=false", "push", "--porcelain"]
    if set_upstream:
        command.append("--set-upstream")
    command.extend([remote, f"HEAD:{target}"])
    print(f"Pushing {commit[:12]} to {remote}/{target.removeprefix('refs/heads/')}…", flush=True)
    try:
        git(*command, cwd=root)
    except SyncError as error:
        raise SyncError(
            f"Push not confirmed; commit {commit[:12]} remains local. {error}\n"
            "For a timeout or connection loss, inspect the remote branch before retrying.\n"
            "After fixing the cause, retry with: python3 scripts/sync_git.py"
        ) from error
    print(f"Pushed: {commit[:12]} → {remote}/{target.removeprefix('refs/heads/')}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except SyncError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
