# /// script
# requires-python = ">=3.14"
# ///
"""Make a dream pass revertible.

Memory is committed to whichever repository git reports for it, one is created
when there is none, and every git command is limited to the memory directory.
Memory that the repository ignores is copied aside instead.
"""

# ruff: noqa: N818, S603, S607, TRY301

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


class Refused(Exception):
    """A step that cannot be done safely."""


def run(memory: Path, *args: str) -> subprocess.CompletedProcess:
    """Run git inside the memory directory.

    Args:
        memory: The memory directory.
        *args: The git arguments.

    Returns:
        The finished process.

    """
    identity = (
        "-c",
        "user.name=dreaming",
        "-c",
        "user.email=dreaming@localhost",
        "-c",
        "commit.gpgsign=false",
    )
    return subprocess.run(
        ["git", "-C", str(memory), *identity, *args],
        capture_output=True,
        text=True,
        check=False,
    )


def git(memory: Path, *args: str) -> str:
    """Run git and fail loudly.

    Args:
        memory: The memory directory.
        *args: The git arguments.

    Returns:
        Its output.

    Raises:
        Refused: With git's message, which names a file a hook rejected.

    """
    done = run(memory, *args)
    if done.returncode:
        message = (done.stderr + done.stdout).strip()
        raise Refused(message)
    return done.stdout.strip()


def is_ignored(memory: Path) -> bool:
    """Say whether an outer repository ignores the memory directory.

    Args:
        memory: The memory directory.

    Returns:
        True when it is ignored and not the repository itself.

    """
    top = run(memory, "rev-parse", "--show-toplevel").stdout.strip()
    if not top or Path(top).resolve() == memory:
        return False
    return run(memory, "check-ignore", "-q", str(memory)).returncode == 0


def snapshots() -> Path:
    """Return where copies of ignored memory are kept.

    Returns:
        `DREAMING_SNAPSHOTS`, or `~/.claude/dreaming-snapshots`.

    """
    chosen = os.environ.get("DREAMING_SNAPSHOTS")
    return Path(chosen) if chosen else Path.home() / ".claude" / "dreaming-snapshots"


def hashes(directory: Path) -> dict[str, str]:
    """Hash the files of a directory.

    Args:
        directory: The directory.

    Returns:
        Relative path to SHA-256.

    """
    return {
        p.relative_to(directory).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(directory.rglob("*"))
        if p.is_file() and ".git" not in p.parts
    }


def commit(memory: Path, message: str) -> str | None:
    """Commit the memory directory and nothing else.

    Args:
        memory: The memory directory.
        message: The commit message.

    Returns:
        The commit, or None when nothing had changed.

    """
    git(memory, "add", "-A", "--", ".")
    if not run(memory, "diff", "--cached", "--quiet", "--", ".").returncode:
        return None
    git(memory, "commit", "-q", "-m", message, "--", ".")
    return git(memory, "rev-parse", "HEAD")


def push(memory: Path) -> str:
    """Push the memory repository when only dream commits are waiting.

    Args:
        memory: The memory directory.

    Returns:
        `pushed`, `up to date`, `no remote` or why nothing was pushed.

    """
    try:
        remotes = git(memory, "remote").split()
        if not remotes:
            return "no remote"
        return send(memory, "origin" if "origin" in remotes else remotes[0])
    except Refused as error:
        return f"not pushed: {error}"


def send(memory: Path, remote: str) -> str:
    """Send the waiting dream commits to the branch of the same name.

    Args:
        memory: The memory directory.
        remote: The remote name.

    Returns:
        `pushed` or `up to date`.

    Raises:
        Refused: If git fails or the push would send anyone else's commit.

    """
    branch = git(memory, "symbolic-ref", "--short", "HEAD")
    listed = git(memory, "ls-remote", remote, f"refs/heads/{branch}")
    if not listed:
        message = f"{remote} has no branch {branch}"
        raise Refused(message)
    log_range = f"{listed.split()[0]}..HEAD"
    subjects = git(memory, "log", "--format=%s", log_range).splitlines()
    if not subjects:
        return "up to date"
    # A push sends the whole branch, so anyone else's commit holds it back.
    if not all(s.startswith(("dream: ", 'Revert "dream: ')) for s in subjects):
        message = "other unpushed commits are on the branch"
        raise Refused(message)
    git(memory, "push", "-q", remote, f"HEAD:refs/heads/{branch}")
    return "pushed"


def snapshot(memory: Path) -> dict:
    """Record the state before a pass.

    Args:
        memory: The memory directory.

    Returns:
        `mode` and the `ref` to go back to, with `created` when a repository was
        made.

    """
    created = bool(run(memory, "rev-parse", "--show-toplevel").returncode)
    if created:
        git(memory, "init", "-q")
    if is_ignored(memory):
        stamp = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%S%fZ")
        target = snapshots() / memory.parent.name / stamp
        shutil.copytree(memory, target / "before")
        return {"mode": "copy", "ref": str(target)}
    made = commit(memory, "dream: snapshot before pass")
    head = made or run(memory, "rev-parse", "-q", "--verify", "HEAD").stdout.strip()
    return {"mode": "git", "ref": head or None, "created": created}


def apply(memory: Path, message: str) -> dict:
    """Record the state after a pass.

    Args:
        memory: The memory directory.
        message: The commit message.

    Returns:
        `mode` and the `ref` that undoes the pass, None when nothing changed or
        the snapshot already holds the ref, with the outcome of the `push` in git
        mode.

    """
    if not is_ignored(memory):
        made = commit(memory, message)
        return {"mode": "git", "ref": made, "push": push(memory)}
    copies = sorted((snapshots() / memory.parent.name).glob("*"))
    if copies:
        (copies[-1] / "after.json").write_text(json.dumps(hashes(memory)))
    return {"mode": "copy", "ref": None}


def log(memory: Path) -> list[dict]:
    """List the passes that can be reverted, newest first.

    Args:
        memory: The memory directory.

    Returns:
        Entries with the `ref` to revert.

    """
    if is_ignored(memory):
        copies = sorted((snapshots() / memory.parent.name).glob("*"), reverse=True)
        return [{"ref": str(c), "message": c.name} for c in copies]
    done = run(
        memory,
        "log",
        "--grep",
        "^dream: apply",
        "--format=%h%x09%ad%x09%s",
        "--date=short",
        "--",
        ".",
    )
    if done.returncode:
        return []
    rows = (line.split("\t", 2) for line in done.stdout.splitlines())
    return [{"ref": h, "date": d, "message": m} for h, d, m in rows]


def restore(memory: Path, copy: Path) -> None:
    """Undo a pass from a copy, keeping what was written afterwards.

    Args:
        memory: The memory directory.
        copy: The snapshot directory.

    Raises:
        Refused: If the path is not one of this memory's snapshots.

    """
    if (
        copy.parent != snapshots() / memory.parent.name
        or not (copy / "before").is_dir()
    ):
        message = f"{copy} is not a snapshot of this memory"
        raise Refused(message)
    before = hashes(copy / "before")
    now = hashes(memory)
    try:
        after = json.loads((copy / "after.json").read_text())
    except FileNotFoundError:
        after = {}
    # Without `after` the pass was never recorded, so every file goes back.
    passed = (
        {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
        if after
        else set(before)
    )
    edited = sorted(
        p for p in passed if after and now.get(p) not in (before.get(p), after.get(p))
    )
    if edited:
        message = "changed since the pass, nothing restored: " + ", ".join(edited)
        raise Refused(message)
    for path in passed:
        if now.get(path) == before.get(path):
            continue
        if path in before:
            (memory / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(copy / "before" / path, memory / path)
        else:
            (memory / path).unlink()


def check_pass(memory: Path, ref: str) -> None:
    """Refuse to revert anything but a pass of this memory.

    Args:
        memory: The memory directory.
        ref: The commit.

    Raises:
        Refused: If it is another kind of commit or reaches outside memory.

    """
    subject = git(memory, "log", "-n1", "--format=%s", ref, "--")
    prefix = git(memory, "rev-parse", "--show-prefix")
    paths = git(
        memory,
        "diff-tree",
        "--no-commit-id",
        "--name-only",
        "-r",
        "--root",
        ref,
    ).splitlines()
    if not subject.startswith("dream: apply") or not all(
        p.startswith(prefix) for p in paths
    ):
        message = f"{ref} is not a dream pass of this memory"
        raise Refused(message)


def revert(memory: Path, ref: str) -> dict:
    """Undo one pass.

    Args:
        memory: The memory directory.
        ref: A commit, or a snapshot directory in copy mode.

    Returns:
        The new commit, or the copy that was restored.

    Raises:
        Refused: If git cannot revert without a conflict.

    """
    if Path(ref).is_absolute():
        restore(memory, Path(ref))
        return {"mode": "copy", "ref": ref}
    check_pass(memory, ref)
    done = run(memory, "revert", "--no-edit", ref)
    if done.returncode:
        run(memory, "revert", "--abort")
        raise Refused(done.stderr.strip())
    return {"mode": "git", "ref": git(memory, "rev-parse", "--short", "HEAD")}


def main() -> None:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=["snapshot", "commit", "log", "revert"])
    parser.add_argument("memory", type=Path)
    parser.add_argument("ref", nargs="?")
    parser.add_argument("--message", default="dream: apply consolidation")
    args = parser.parse_args()
    memory = args.memory.resolve()
    try:
        if not memory.is_dir():
            message = f"no such memory directory: {memory}"
            raise Refused(message)
        match args.command:
            case "snapshot":
                result = snapshot(memory)
            case "commit":
                result = apply(memory, args.message)
            case "log":
                result = log(memory)
            case _:
                if not args.ref:
                    message = "revert needs a ref"
                    raise Refused(message)
                result = revert(memory, args.ref)
    except Refused as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
