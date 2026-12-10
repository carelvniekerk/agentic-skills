# /// script
# requires-python = ">=3.14"
# ///
"""Propose and apply cleanup and consolidation of project directories."""

import argparse
import json
import shutil
import sys
from pathlib import Path

import projects
import vault

SCRATCH = ("-private-tmp", "-private-var", "-tmp-")


def first_cwd(directory: Path) -> str | None:
    """Return the working directory a project directory belongs to.

    Args:
        directory: The project directory.

    Returns:
        The path, or None when no transcript records one.

    """
    cwds: list[str] = []
    for path in sorted(directory.glob("*.jsonl")):
        with path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if '"cwd"' not in line:
                    continue
                try:
                    cwd = json.loads(line).get("cwd")
                except json.JSONDecodeError:
                    continue
                if cwd:
                    cwds.append(cwd)
                    break
    found = projects.roots(directory.name, list(dict.fromkeys(cwds)))
    return found[0] if found else None


def junk() -> None:
    """Print the directories that look like scratch or hold nothing."""
    found = []
    for directory in projects.directories():
        reason = None
        if directory.name.startswith(SCRATCH):
            reason = "scratch directory"
        elif not any(p.is_file() for p in directory.rglob("*")):
            reason = "empty"
        elif not any(directory.rglob("*.jsonl")) and not projects.memory_files(
            directory,
        ):
            reason = "no transcript and no memory"
        if reason:
            size = sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())
            found.append(
                {"directory": directory.name, "reason": reason, "size_bytes": size},
            )
    print(json.dumps({"junk": found}, indent=1))


def known(names: list[str]) -> list[Path]:
    """Resolve names to project directories.

    Args:
        names: Directory names.

    Returns:
        Their paths.

    Raises:
        vault.Refused: If a name is not a project directory.

    """
    held = {d.name: d for d in projects.directories()}
    unknown = [n for n in names if n not in held]
    if unknown:
        message = "not project directories: " + ", ".join(unknown)
        raise vault.Refused(message)
    return [held[n] for n in names]


def cleanup(delete: list[str], exclude: list[str], *, yes: bool) -> int:
    """Delete or exclude the chosen directories.

    Args:
        delete: Directories to remove from disk.
        exclude: Directories to leave out of the backup.
        yes: Whether the user agreed.

    Returns:
        The exit code.

    """
    doomed = known(delete)
    known(exclude)
    if not yes:
        print(json.dumps({"would_delete": delete, "would_exclude": exclude}))
        return vault.DECIDE
    if exclude:
        # Only the ignore lines: recording a review is for the `exclude` command.
        repo, _ = vault.repository()
        vault.add_ignores(
            repo,
            (vault.ignore_line(name, directory=True) for name in exclude),
        )
    held = []
    for directory in doomed:
        shutil.rmtree(directory)
    if exclude:
        held = vault.tops(vault.held_exclusions(repo))
    print(json.dumps({"deleted": delete, "excluded": exclude, "needs_purge": held}))
    return 0


def groups() -> None:
    """Print directories that seem to be one project and are not yet grouped."""
    grouped = {d for members in projects.groups().values() for d in members}
    by_remote: dict[str, list[str]] = {}
    by_name: dict[str, list[str]] = {}
    for directory in projects.directories():
        cwd = first_cwd(directory)
        if not cwd or directory.name in grouped:
            continue
        url = projects.remote(cwd)
        if url:
            name = url.rstrip("/").removesuffix(".git").split("/")[-1]
            by_remote.setdefault(f"{name}\0{url}", []).append(directory.name)
        else:
            by_name.setdefault(Path(cwd).name, []).append(directory.name)
    found = [
        {"name": key.split("\0")[0], "directories": members, "why": why}
        for why, held in (
            ("same git remote", by_remote),
            ("same folder name", by_name),
        )
        for key, members in held.items()
        if len(members) > 1
    ]
    print(json.dumps({"groups": found}, indent=1))


def group(name: str, members: list[str]) -> None:
    """Record a grouping. No file is moved.

    Args:
        name: The project name.
        members: Directory names.

    """
    known(members)
    projects.record_group(name, members)
    print(json.dumps({"name": name, "directories": members}))


def main() -> None:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("junk")
    clean = commands.add_parser("cleanup")
    clean.add_argument("--delete", action="extend", nargs="+", default=[])
    clean.add_argument("--exclude", action="extend", nargs="+", default=[])
    clean.add_argument("--yes", action="store_true")
    commands.add_parser("groups")
    join = commands.add_parser("group")
    join.add_argument("name")
    join.add_argument("directories", nargs="+")
    args = vault.parse(parser, sys.argv[1:])
    code = 0
    try:
        match args.command:
            case "junk":
                junk()
            case "cleanup":
                code = cleanup(args.delete, args.exclude, yes=args.yes)
            case "groups":
                groups()
            case "group":
                group(args.name, args.directories)
    except vault.Refused as error:
        print(error, file=sys.stderr)
        code = vault.REFUSED
    sys.exit(code)


if __name__ == "__main__":
    main()
