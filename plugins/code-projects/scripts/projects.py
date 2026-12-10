"""Map the directories under the projects root to projects."""

# ruff: noqa: INP001, S603, S607

import json
import os
import re
import subprocess
from pathlib import Path


def root() -> Path:
    """Return the projects root.

    Returns:
        `CODE_PROJECTS_ROOT`, or `~/.claude/projects`.

    """
    chosen = os.environ.get("CODE_PROJECTS_ROOT")
    return Path(chosen) if chosen else Path.home() / ".claude" / "projects"


def cache_dir() -> Path:
    """Return the cache directory.

    Returns:
        `CODE_PROJECTS_CACHE`, or `~/.cache/code-projects`.

    """
    chosen = os.environ.get("CODE_PROJECTS_CACHE")
    return Path(chosen) if chosen else Path.home() / ".cache" / "code-projects"


def directories() -> list[Path]:
    """List the project directories.

    Returns:
        The directories directly under the root, without hidden ones.

    """
    base = root()
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and p.name[0] != ".")


def roots(directory: str, cwds: list[str]) -> list[str]:
    """Pick the working directories a project directory belongs to.

    A session can move to another folder, so only a working directory whose
    encoded form is the directory name counts. Long paths are shortened by
    Claude Code, so the first one recorded is the fallback.

    Args:
        directory: Name of the project directory.
        cwds: Working directories recorded in its transcripts.

    Returns:
        The matching working directories.

    """
    exact = [c for c in cwds if re.sub(r"[^A-Za-z0-9]", "-", c) == directory]
    return exact or cwds[:1]


def groups() -> dict[str, list[str]]:
    """Read the recorded groupings of directories.

    Returns:
        Project name to directory names.

    """
    try:
        return json.loads((root() / "projects.json").read_text())
    except FileNotFoundError:
        return {}


def record_group(name: str, members: list[str]) -> None:
    """Record that several directories are one project.

    Args:
        name: The project name.
        members: Directory names under the root.

    """
    held = {
        key: [d for d in value if d not in members]
        for key, value in groups().items()
        if key != name
    }
    held = {key: value for key, value in held.items() if value}
    held[name] = members
    (root() / "projects.json").write_text(json.dumps(held, indent=2) + "\n")


def remote(cwd: str) -> str | None:
    """Return the git remote of a working directory.

    Args:
        cwd: A project's working directory.

    Returns:
        The origin URL, or None when there is none.

    """
    if not Path(cwd).is_dir():
        return None
    done = subprocess.run(
        ["git", "-C", cwd, "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=False,
    )
    return done.stdout.strip() or None


def memory_files(directory: Path) -> int:
    """Count the memory files of a project directory.

    Args:
        directory: The project directory.

    Returns:
        The number of Markdown files under `memory/`.

    """
    return sum(1 for _ in (directory / "memory").rglob("*.md"))


def display_name(path: str, taken: set[str]) -> str:
    """Name a project after its folder, adding the parent on a clash.

    Args:
        path: The project's working directory, or its directory name.
        taken: Names already given out.

    Returns:
        A name not in `taken`.

    """
    parts = Path(path).parts
    for length in range(1, len(parts) + 1):
        name = "/".join(parts[-length:])
        if name not in taken:
            return name
    return f"{path} ({len(taken)})"
