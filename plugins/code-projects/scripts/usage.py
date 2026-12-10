"""Read token usage from Claude Code transcripts.

A request is logged once per content block, so rows are keyed on the message and
request ids and the line with the most output tokens wins. Advisor calls appear
only as iterations of the request that made them.
"""

# ruff: noqa: INP001, TC003

import json
import os
from pathlib import Path

CACHE_VERSION = 2


def tokens(use: dict) -> dict:
    """Normalise a usage block to the five token kinds.

    Args:
        use: A `usage` block or one of its iterations.

    Returns:
        Token counts by kind.

    """
    split = use.get("cache_creation") or {}
    short = split.get("ephemeral_5m_input_tokens", 0)
    long = split.get("ephemeral_1h_input_tokens", 0)
    if not split:
        short = use.get("cache_creation_input_tokens", 0)
    return {
        "input": use.get("input_tokens", 0),
        "output": use.get("output_tokens", 0),
        "cache_read": use.get("cache_read_input_tokens", 0),
        "cache_write_5m": short,
        "cache_write_1h": long,
    }


def requests(record: dict) -> list[dict]:
    """Return the billed requests of one transcript line.

    Args:
        record: A parsed transcript line.

    Returns:
        One row for the request and one for each advisor call in it.

    """
    message = record.get("message")
    if record.get("type") != "assistant" or not isinstance(message, dict):
        return []
    use = message.get("usage")
    if not use:
        return []
    key = f"{message.get('id')}/{record.get('requestId')}"
    shared = {
        "time": record.get("timestamp", ""),
        "cwd": record.get("cwd", ""),
        "speed": use.get("speed"),
        "geo": use.get("inference_geo"),
    }
    server = use.get("server_tool_use") or {}
    rows: list[dict] = [
        {
            **shared,
            "key": key,
            "model": message.get("model", "unknown"),
            "tokens": tokens(use),
            "searches": server.get("web_search_requests", 0),
            "advisor": False,
        },
    ]
    rows.extend(
        {
            **shared,
            "key": f"{key}/{number}",
            "model": item.get("model", "unknown"),
            "tokens": tokens(item),
            "searches": 0,
            "advisor": True,
        }
        for number, item in enumerate(use.get("iterations") or [])
        if item.get("type") == "advisor_message"
    )
    return [row for row in rows if any(row["tokens"].values())]


def parse(path: Path) -> dict:
    """Read one transcript.

    Args:
        path: The transcript file.

    Returns:
        Its request rows, the working directories it records and the number of
        lines that were not valid JSON.

    """
    rows: dict[str, dict] = {}
    cwds: list[str] = []
    bad = 0
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            if not isinstance(record, dict):
                continue
            cwd = record.get("cwd")
            if cwd and cwd not in cwds:
                cwds.append(cwd)
            for row in requests(record):
                held = rows.get(row["key"])
                if not held or row["tokens"]["output"] >= held["tokens"]["output"]:
                    rows[row["key"]] = row
    return {"rows": list(rows.values()), "cwds": cwds, "bad_lines": bad}


class Cache:
    """Parsed transcripts, reused while a file keeps its size and time."""

    def __init__(self, directory: Path) -> None:
        """Load the cache from a directory.

        Args:
            directory: Where the cache file lives.

        """
        self.path = directory / "usage-cache.json"
        self.seen: dict[str, dict] = {}
        try:
            held = json.loads(self.path.read_text())
        except FileNotFoundError, json.JSONDecodeError:
            held = {}
        self.held = held.get("files", {}) if held.get("v") == CACHE_VERSION else {}

    def read(self, path: Path) -> dict:
        """Return the parsed transcript, from the cache when it is current.

        Args:
            path: The transcript file.

        Returns:
            What `parse` returns.

        """
        stat = path.stat()
        stamp = [stat.st_size, stat.st_mtime_ns]
        entry: dict | None = self.held.get(str(path))
        if not entry or entry["stamp"] != stamp:
            entry = {"stamp": stamp, "data": parse(path)}
        self.seen[str(path)] = entry
        return entry["data"]

    def save(self) -> None:
        """Write the entries that were read, dropping deleted files."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        partial = self.path.with_suffix(f".{os.getpid()}.tmp")
        partial.write_text(json.dumps({"v": CACHE_VERSION, "files": self.seen}))
        partial.replace(self.path)
