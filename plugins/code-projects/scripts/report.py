# /// script
# requires-python = ">=3.14"
# ///
"""Print the usage report as JSON and keep a copy for the mod."""

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import pricing
import projects
import usage

REPORT_VERSION = 1
DEFAULT_DAYS = 30
KINDS = ("input", "output", "cache_read", "cache_write_5m", "cache_write_1h")


def total(rows: list[dict]) -> dict:
    """Sum tokens and cost over rows.

    Args:
        rows: Priced request rows.

    Returns:
        `tokens` and `cost_usd`, the latter None when no row has a price.

    """
    priced = [r["cost"] for r in rows if r["cost"] is not None]
    return {
        "tokens": {k: sum(r["tokens"][k] for r in rows) for k in KINDS},
        "cost_usd": sum(priced) if priced or not rows else None,
    }


def split(rows: list[dict], key: str, label: str) -> list[dict]:
    """Total the rows per value of one field.

    Args:
        rows: Priced request rows.
        key: The field to group by.
        label: The name of that value in the output.

    Returns:
        One entry per value, ordered by value.

    """
    parts: dict[str, list[dict]] = {}
    for row in rows:
        parts.setdefault(row[key], []).append(row)
    return [{label: value, **total(parts[value])} for value in sorted(parts)]


def read_directory(
    directory: Path,
    cache: usage.Cache,
) -> tuple[list[dict], list[str], int]:
    """Read the transcripts of one project directory.

    Args:
        directory: The project directory.
        cache: Parsed transcripts.

    Returns:
        The rows, the recorded working directories and the unreadable lines.

    """
    rows: list[dict] = []
    cwds: list[str] = []
    bad = 0
    for path in sorted(directory.rglob("*.jsonl")):
        parts = path.relative_to(directory).parts
        subagent = len(parts) > 1
        if parts[0] == "memory":
            continue
        data = cache.read(path)
        bad += data["bad_lines"]
        cwds.extend(c for c in data["cwds"] if not subagent and c not in cwds)
        session = parts[0] if subagent else path.stem
        rows.extend(
            {**row, "session": session, "subagent": subagent} for row in data["rows"]
        )
    return rows, cwds, bad


def project(name: str, members: list[dict]) -> dict:
    """Describe one project.

    Args:
        name: Its name.
        members: What was read from each of its directories.

    Returns:
        The project entry of the report.

    """
    rows = [r for m in members for r in m["rows"]]
    sessions = split(rows, "session", "id")
    for entry in sessions:
        entry["date"] = max(r["date"] for r in rows if r["session"] == entry["id"])
    return {
        "name": name,
        "directories": [m["directory"].name for m in members],
        "roots": [r for m in members for r in m["roots"]],
        **total(rows),
        "subagent_cost_usd": sum(r["cost"] or 0 for r in rows if r["subagent"]),
        "advisor_cost_usd": sum(r["cost"] or 0 for r in rows if r["advisor"]),
        "memory_files": sum(projects.memory_files(m["directory"]) for m in members),
        "models": split(rows, "model", "model"),
        "days": split(rows, "date", "date"),
        "sessions": sorted(sessions, key=lambda s: s["date"], reverse=True),
    }


def attribute(read: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Give every request to one directory.

    Moving or resuming a session copies its transcript, so one request can sit in
    several directories. It goes to the one named after the folder it ran in.

    Args:
        read: Rows by directory name.

    Returns:
        The rows by directory name, each request once.

    """
    held: dict[str, tuple[bool, int, str, dict]] = {}
    for name, rows in read.items():
        for row in rows:
            home = re.sub(r"[^A-Za-z0-9]", "-", row["cwd"]) == name
            rank = (home, row["tokens"]["output"])
            if row["key"] not in held or rank > held[row["key"]][:2]:
                held[row["key"]] = (*rank, name, row)
    kept: dict[str, list[dict]] = {name: [] for name in read}
    for *_, name, row in held.values():
        kept[name].append(row)
    return kept


def last_backup() -> str | None:
    """Return when the last push happened.

    Returns:
        The time `vault.py` recorded, or None.

    """
    try:
        state = json.loads((projects.cache_dir() / "state.json").read_text())
    except FileNotFoundError:
        return None
    return state.get("last_backup")


def build(days: int) -> dict:
    """Build the report over the last `days` days.

    Args:
        days: The length of the window.

    Returns:
        The report.

    """
    now = dt.datetime.now(dt.UTC)
    since = now - dt.timedelta(days=days)
    table = pricing.load()
    cache = usage.Cache(projects.cache_dir())
    grouped = {d: name for name, ds in projects.groups().items() for d in ds}
    members: dict[str, list[dict]] = {}
    unpriced: set[str] = set()
    taken: set[str] = set(grouped.values())
    bad = 0
    read = {}
    for directory in projects.directories():
        read[directory] = read_directory(directory, cache)
    attributed = attribute({d.name: rows for d, (rows, _, _) in read.items()})
    for directory, (_, cwds, broken) in read.items():
        bad += broken
        kept = []
        for row in attributed[directory.name]:
            if (
                not row["time"]
                or dt.datetime.fromisoformat(row["time"]).astimezone() < since
            ):
                continue
            price = pricing.cost(row, table)
            if price is None:
                unpriced.add(row["model"])
            local = dt.datetime.fromisoformat(row["time"]).astimezone()
            kept.append({**row, "cost": price, "date": local.date().isoformat()})
        roots = projects.roots(directory.name, cwds)
        name = grouped.get(directory.name)
        if name is None:
            if not kept and not projects.memory_files(directory):
                continue
            name = projects.display_name(roots[0] if roots else directory.name, taken)
            taken.add(name)
        members.setdefault(name, []).append(
            {"directory": directory, "rows": kept, "roots": roots},
        )
    cache.save()
    if bad:
        print(f"{bad} transcript lines were not valid JSON", file=sys.stderr)
    return {
        "version": REPORT_VERSION,
        "days": days,
        "generated_at": now.isoformat(timespec="seconds"),
        "prices_as_of": table["as_of"],
        "unpriced_models": sorted(unpriced),
        "last_backup": last_backup(),
        "projects": [project(name, members[name]) for name in sorted(members)],
    }


def retention_days() -> int:
    """Return how long Claude Code keeps transcripts, from the user settings.

    Returns:
        `cleanupPeriodDays`, or 30 when it is not set.

    """
    try:
        settings = json.loads((Path.home() / ".claude" / "settings.json").read_text())
    except FileNotFoundError:
        return DEFAULT_DAYS
    return settings.get("cleanupPeriodDays", DEFAULT_DAYS)


def shortened(report: dict, name: str | None) -> dict:
    """Cut the report down to what fits in a conversation.

    Args:
        report: The full report.
        name: One project to show in full, or None for the totals of all.

    Returns:
        The report without per-session detail, or with one project only.

    """
    if name:
        found = [p for p in report["projects"] if p["name"] == name]
        return {**report, "projects": found}
    detail = ("sessions", "days", "roots", "directories")
    return {
        **report,
        "projects": [
            {k: v for k, v in p.items() if k not in detail} for p in report["projects"]
        ],
    }


def main() -> None:
    """Print the report and write the full one to the cache directory."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--days", type=int)
    view = parser.add_mutually_exclusive_group()
    view.add_argument("--summary", action="store_true", help="totals per project")
    view.add_argument("--project", help="one project in full")
    args = parser.parse_args()
    report = build(args.days or retention_days())
    target = projects.cache_dir() / "report.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(f".{os.getpid()}.tmp")
    partial.write_text(json.dumps(report))
    partial.replace(target)
    if args.summary or args.project:
        report = shortened(report, args.project)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
