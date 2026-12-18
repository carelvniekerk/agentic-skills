#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""Search DESIGN.md design systems and copy one into a project.

Usage:
    find_design.py search [term ...] [--local-dir DIR]
    find_design.py install --source local|remote --slug SLUG [--dest PATH] [--force]

Sources:
    local   <skill>/references/systems/<slug>/DESIGN.md, the user's own files.
    remote  VoltAgent/awesome-design-md, read from raw.githubusercontent.com.

Environment:
    FIND_DESIGN_LOCAL      replaces the local directory.
    FIND_DESIGN_REPO_BASE  replaces the remote base URL, and file:// works.

Exit codes: 0 done, 2 error, 3 the destination exists and --force was not given.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_BASE = "https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main"
LOCAL_DEFAULT = Path(__file__).resolve().parent.parent / "references" / "systems"
SLUG = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
ENTRY = re.compile(
    r"^- \[\*\*(?P<name>[^\]]+?)\*\*\]\(https://getdesign\.md/(?P<slug>[^/)]+)/design-md\)"
    r"\s*-\s*(?P<description>.*)$",
)
TIMEOUT_SECONDS = 30
MAX_BYTES = 2_000_000
EXIT_ERROR = 2
EXIT_EXISTS = 3


@dataclass
class Entry:
    """One design system that a search can return."""

    source: str
    slug: str
    name: str
    description: str
    score: int = 0


def base_url() -> str:
    """Return the remote base URL without a trailing slash."""
    return os.environ.get("FIND_DESIGN_REPO_BASE", DEFAULT_BASE).rstrip("/")


def local_dir(override: str | None) -> Path:
    """Return the directory that holds the user's own design systems."""
    chosen = override or os.environ.get("FIND_DESIGN_LOCAL")
    return Path(chosen).expanduser() if chosen else LOCAL_DEFAULT


def fetch(url: str) -> bytes:
    """Download a URL, refusing anything over MAX_BYTES."""
    request = urllib.request.Request(url, headers={"User-Agent": "find-design"})  # noqa: S310
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        message = f"{url} is larger than {MAX_BYTES} bytes"
        raise ValueError(message)
    return data


def frontmatter_value(text: str, key: str) -> str:
    """Read a single-line value from the YAML frontmatter, or return ''."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith(f"{key}:"):
            value = line.split(":", 1)[1].strip().strip("\"'")
            return "" if value in {">", ">-", "|", "|-"} else value
    return ""


def first_heading(text: str) -> str:
    """Return the first Markdown heading, or ''."""
    for line in text.splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return ""


def local_entries(directory: Path) -> list[Entry]:
    """List the design systems in the local directory."""
    entries: list[Entry] = []
    if not directory.is_dir():
        return entries
    for path in sorted(directory.glob("*/DESIGN.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        name = (
            frontmatter_value(text, "name") or first_heading(text) or path.parent.name
        )
        entries.append(
            Entry(
                "local",
                path.parent.name,
                name,
                frontmatter_value(text, "description"),
            ),
        )
    return entries


def remote_entries() -> list[Entry]:
    """List the design systems in the awesome-design-md README."""
    text = fetch(f"{base_url()}/README.md").decode("utf-8", errors="replace")
    entries: list[Entry] = []
    for line in text.splitlines():
        match = ENTRY.match(line.strip())
        if match and SLUG.match(match["slug"]):
            entries.append(
                Entry(
                    "remote",
                    match["slug"],
                    match["name"],
                    match["description"].strip(),
                ),
            )
    return entries


def score(entry: Entry, terms: list[str]) -> int:
    """Rank an entry for the terms: slug and name count most, the description least."""
    total = 0
    for term in terms:
        if term == entry.slug.lower():
            total += 10
        if term in entry.slug.lower():
            total += 3
        if term in entry.name.lower():
            total += 2
        if term in entry.description.lower():
            total += 1
    return total


def search(terms: list[str], directory: Path) -> dict[str, object]:
    """Return the ranked entries, local first, and the remote error if any."""
    lowered = [t.lower() for t in terms]
    entries = local_entries(directory)
    remote_error: str | None = None
    try:
        entries += remote_entries()
    except (OSError, ValueError) as error:
        remote_error = f"{type(error).__name__}: {error}"
    for entry in entries:
        entry.score = score(entry, lowered) if lowered else 1
    hits = [e for e in entries if e.score > 0]
    hits.sort(key=lambda e: (-e.score, e.source != "local", e.slug))
    return {
        "terms": terms,
        "local_dir": str(directory),
        "local_count": sum(e.source == "local" for e in entries),
        "remote_count": sum(e.source == "remote" for e in entries),
        "remote_error": remote_error,
        "results": [asdict(e) for e in hits],
    }


def install(source: str, slug: str, dest: Path, directory: Path, *, force: bool) -> int:
    """Copy or download one DESIGN.md to dest, and return the exit code."""
    if not SLUG.match(slug):
        print(f"invalid slug: {slug!r}", file=sys.stderr)
        return EXIT_ERROR
    if dest.exists() and not force:
        print(f"{dest} already exists", file=sys.stderr)
        return EXIT_EXISTS
    try:
        if source == "local":
            data = (directory / slug / "DESIGN.md").read_bytes()
        else:
            data = fetch(f"{base_url()}/design-md/{slug}/DESIGN.md")
    except (OSError, ValueError) as error:
        print(f"cannot read {source} design {slug!r}: {error}", file=sys.stderr)
        return EXIT_ERROR
    if not data.strip():
        print(f"{source} design {slug!r} is empty", file=sys.stderr)
        return EXIT_ERROR
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=dest.parent,
        delete=False,
        suffix=".tmp",
    ) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(dest)
    print(
        json.dumps(
            {
                "installed": str(dest),
                "bytes": len(data),
                "source": source,
                "slug": slug,
            },
        ),
    )
    return 0


def main() -> int:
    """Parse the command line and run one command."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    find = sub.add_parser("search")
    find.add_argument("terms", nargs="*")
    find.add_argument("--local-dir")
    put = sub.add_parser("install")
    put.add_argument("--source", choices=["local", "remote"], required=True)
    put.add_argument("--slug", required=True)
    put.add_argument("--dest", default="DESIGN.md")
    put.add_argument("--force", action="store_true")
    put.add_argument("--local-dir")
    args = parser.parse_args()
    directory = local_dir(args.local_dir)
    if args.command == "search":
        print(json.dumps(search(args.terms, directory), indent=2))
        return 0
    return install(args.source, args.slug, Path(args.dest), directory, force=args.force)


if __name__ == "__main__":
    sys.exit(main())
