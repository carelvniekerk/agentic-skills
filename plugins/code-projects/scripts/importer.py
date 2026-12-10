# /// script
# requires-python = ">=3.14"
# ///
"""Bring one session from the other machine's branch into a local project."""

# ruff: noqa: PLR2004

import argparse
import json
import re
import sys
from pathlib import PurePosixPath

import vault

SESSION = re.compile(r"[A-Za-z0-9-]+")


def sessions(machine: str) -> None:
    """Print the sessions on a machine's branch.

    Args:
        machine: The other machine id.

    """
    _, files = vault.remote_files(machine)
    found = [
        {"session": PurePosixPath(path).stem, "directory": path.split("/")[0]}
        for _, path in files
        if len(path.split("/")) == 2 and path.endswith(".jsonl")
    ]
    print(json.dumps({"sessions": found}, indent=1))


def machines() -> None:
    """Print the machines that have a branch on the remote."""
    print(json.dumps({"machines": vault.remote_machines()}))


def bring(machine: str, session: str, into: str) -> None:
    """Write a session and its subagent files, never over an existing file.

    Args:
        machine: The other machine id.
        session: The session id.
        into: The local project directory.

    Raises:
        vault.Refused: If the names are invalid, the session is not on the
            branch or any target file exists.

    """
    if not SESSION.fullmatch(session) or "/" in into or into.startswith("."):
        message = "invalid session or directory name"
        raise vault.Refused(message)
    repo, files = vault.remote_files(machine)
    wanted = {}
    for sha, path in files:
        parts = PurePosixPath(path).parts
        if len(parts) < 2 or ".." in parts:
            continue
        if (len(parts) == 2 and parts[1] == f"{session}.jsonl") or parts[1] == session:
            wanted[repo.joinpath(into, *parts[1:])] = sha
    if not wanted:
        message = f"session {session} is not on mac/{machine}"
        raise vault.Refused(message)
    present = [str(target) for target in wanted if target.exists()]
    if present:
        message = "refusing to overwrite:\n" + "\n".join(present)
        raise vault.Refused(message)
    for target, sha in wanted.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(vault.blob(repo, sha))
    print(json.dumps({"written": [str(t.relative_to(repo)) for t in wanted]}))


def main() -> None:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("machines")
    commands.add_parser("list").add_argument("machine")
    take = commands.add_parser("import")
    take.add_argument("machine")
    take.add_argument("session")
    take.add_argument("--into", required=True)
    args = vault.parse(parser, sys.argv[1:])
    try:
        if args.command == "machines":
            machines()
        elif args.command == "list":
            sessions(args.machine)
        else:
            bring(args.machine, args.session, args.into)
    except vault.Refused as error:
        print(error, file=sys.stderr)
        sys.exit(vault.REFUSED)


if __name__ == "__main__":
    main()
