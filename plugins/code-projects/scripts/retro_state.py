# /// script
# requires-python = ">=3.14"
# ///
"""Track which sessions have had their retro."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


def root() -> Path:
    """Return the projects root.

    Returns:
        `CODE_PROJECTS_ROOT`, or `~/.claude/projects`.

    """
    chosen = os.environ.get("CODE_PROJECTS_ROOT")
    return Path(chosen) if chosen else Path.home() / ".claude" / "projects"


def transcripts() -> dict[str, Path]:
    """Find the main transcripts.

    Returns:
        Session id to file.

    """
    return {path.stem: path for path in sorted(root().glob("*/*.jsonl"))}


def digest(path: Path) -> str:
    """Hash a transcript.

    Args:
        path: The file.

    Returns:
        The SHA-256 of its content.

    """
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def state() -> dict[str, str]:
    """Read what has been processed.

    Returns:
        Session id to the hash it had at its retro.

    """
    try:
        return json.loads((root() / "retro-state.json").read_text())
    except FileNotFoundError:
        return {}


def due(limit: int | None) -> None:
    """Print the sessions changed since their retro, oldest first.

    Args:
        limit: The most to return, or None for all.

    """
    done = state()
    pending = sorted(
        (
            (path.stat().st_mtime, session, path)
            for session, path in transcripts().items()
            if done.get(session) != digest(path)
        ),
    )
    chosen = [
        {"session": session, "directory": path.parent.name, "file": str(path)}
        for _, session, path in pending[:limit]
    ]
    print(json.dumps({"due": chosen, "total_due": len(pending)}, indent=1))


def record(sessions: list[str]) -> None:
    """Mark sessions as processed at their current content.

    Args:
        sessions: Session ids.

    """
    files = transcripts()
    missing = [s for s in sessions if s not in files]
    if missing:
        print("no such session: " + ", ".join(missing), file=sys.stderr)
        sys.exit(1)
    held = state() | {s: digest(files[s]) for s in sessions}
    (root() / "retro-state.json").write_text(json.dumps(held, indent=1) + "\n")


def main() -> None:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("due").add_argument("--limit", type=int)
    commands.add_parser("record").add_argument("sessions", nargs="+")
    args = parser.parse_args()
    if args.command == "due":
        due(args.limit)
    else:
        record(args.sessions)


if __name__ == "__main__":
    main()
