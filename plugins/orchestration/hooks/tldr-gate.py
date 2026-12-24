#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""Stop hook: note a long reply that has no summary, so Claude can offer a TL;DR.

The hook does not judge whether a TL;DR helps. It counts words outside code
blocks, applies a few cheap rules and, when they pass, states the facts as
context. The main model, which has the conversation, then decides and calls
orchestration:reply-tldr. The text is factual, because imperative text injected
mid-conversation can trip Claude's prompt-injection defences.

Rules, in order, with the verdict each one logs:
    short     fewer prose words than the threshold (default 450)
    summary   a TL;DR, summary or bottom-line label opens or closes the reply
    question  the reply ends in a question, so the user needs to answer it
    cooldown  fewer than three replies since the last note in this session
    delegated another T3 Code agent opened the session, so its parent reads the
              reply and a summary after it could replace the report
Everything else fires.

Settings, read from the environment:
    ORCHESTRATION_TLDR=off             never fires
    ORCHESTRATION_TLDR_MIN_WORDS=N     the word threshold
    ORCHESTRATION_TLDR_COOLDOWN=N      replies between two notes

The hook fails open on every path: unreadable input, an unwritable data
directory or a bad setting all exit 0 and never keep a turn from ending. When
it cannot store its cooldown state it stays silent, because a note that cannot
be rate-limited is the failure this hook exists to avoid. It logs counts and
verdicts to a file in the plugin data directory and never the text of a reply.
"""

import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

DEFAULT_MIN_WORDS = 450
DEFAULT_COOLDOWN = 3
STATE_MAX_AGE = timedelta(days=7)
LOG_MAX_BYTES = 262_144
LOG_KEEP_LINES = 1_000
EDGE_LINES = 3
DELEGATED_MARKER = "[T3 Code: the agent in T3 thread "

SWITCH_VAR = "ORCHESTRATION_TLDR"
MIN_WORDS_VAR = "ORCHESTRATION_TLDR_MIN_WORDS"
COOLDOWN_VAR = "ORCHESTRATION_TLDR_COOLDOWN"

FENCE = re.compile(r"^[ \t]*(```|~~~)")
SUMMARY_LABEL = re.compile(
    r"^\W*(?:tl;?\s?dr|bottom line|in short|short version|summary|key takeaways?)\b",
    re.IGNORECASE,
)
TRAILING_MARKUP = "*_`\"')] \t"


@dataclass(frozen=True, slots=True)
class Reply:
    """What the gate needs to know about the last assistant message."""

    words: int
    has_summary: bool
    asks_question: bool


@dataclass(frozen=True, slots=True)
class Session:
    """Per-session counters that rate-limit the note."""

    stops: int = 0
    last_fired: int = 0
    updated: str = ""


def read_int(name: str, default: int) -> int:
    """Read a positive integer setting from the environment.

    Args:
        name: The environment variable to read.
        default: The value to use when it is unset, not a number or below one.

    Returns:
        The setting, or the default.

    """
    try:
        value = int(os.environ.get(name, ""))
    except ValueError:
        return default
    return value if value > 0 else default


def strip_code(text: str) -> str:
    """Drop fenced code blocks. An unclosed fence drops the rest of the text.

    Args:
        text: A markdown message.

    Returns:
        The message without the lines inside fences or on the fences.

    """
    kept: list[str] = []
    open_fence: str | None = None
    for line in text.splitlines():
        match = FENCE.match(line)
        if open_fence is None:
            if match:
                open_fence = match.group(1)
            else:
                kept.append(line)
        elif match and match.group(1) == open_fence:
            open_fence = None
    return "\n".join(kept)


def inspect(message: str) -> Reply:
    """Measure a message the way the gate needs.

    Args:
        message: The last assistant message.

    Returns:
        Its word count outside code, whether a summary label opens or closes
        it, and whether it ends in a question.

    """
    prose = strip_code(message)
    lines = [line.strip() for line in prose.splitlines() if line.strip()]
    edges = [*lines[:EDGE_LINES], *lines[-EDGE_LINES:]]
    return Reply(
        words=len(prose.split()),
        has_summary=any(SUMMARY_LABEL.match(line) for line in edges),
        asks_question=bool(lines) and lines[-1].rstrip(TRAILING_MARKUP).endswith("?"),
    )


def verdict(
    reply: Reply,
    *,
    min_words: int,
    replies_since_note: int | None,
    cooldown: int,
) -> str:
    """Apply the rules in order.

    Args:
        reply: The measured message.
        min_words: The word threshold.
        replies_since_note: Replies since the last note in this session, or
            None when there has been none.
        cooldown: The least number of replies between two notes.

    Returns:
        One of short, summary, question, cooldown or fire.

    """
    if reply.words < min_words:
        return "short"
    if reply.has_summary:
        return "summary"
    if reply.asks_question:
        return "question"
    if replies_since_note is not None and replies_since_note < cooldown:
        return "cooldown"
    return "fire"


def is_delegated(transcript: object) -> bool:
    """Tell whether another T3 Code agent wrote the session's first prompt.

    Args:
        transcript: The transcript path from the hook input.

    Returns:
        True when the first typed prompt opens with the T3 Code marker. False
        when it does not, or when the transcript cannot be read.

    """
    if not isinstance(transcript, str):
        return False
    try:
        with Path(transcript).open(encoding="utf-8") as handle:
            for line in handle:
                entry = json.loads(line)
                if entry.get("type") != "user" or entry.get("isMeta"):
                    continue
                content = entry.get("message", {}).get("content")
                if isinstance(content, list):
                    content = "".join(block.get("text", "") for block in content)
                if content:
                    return content.startswith(DELEGATED_MARKER)
    except OSError, ValueError, AttributeError, TypeError:
        return False
    return False


def note(words: int, cooldown: int) -> str:
    """Write the context the model sees, as facts.

    Args:
        words: The prose word count of the last reply.
        cooldown: The least number of replies between two notes.

    Returns:
        The additionalContext text.

    """
    return (
        f"The last reply has about {words} words outside code blocks and no "
        "summary labelled at its start or end. "
        "The skill orchestration:reply-tldr judges whether a TL;DR helps the "
        "reader and writes it when it does. "
        "This note comes from the orchestration Stop hook, which notes a reply "
        f"at most once every {cooldown} replies and never for a reply that "
        "ends in a question."
    )


def data_dir_from(argv: list[str]) -> Path | None:
    """Find the data directory the hook configuration passes in.

    Args:
        argv: The command line, after the script name.

    Returns:
        The directory, or None when the flag is missing or the placeholder was
        not substituted.

    """
    if "--data-dir" not in argv:
        return None
    index = argv.index("--data-dir") + 1
    if index >= len(argv) or argv[index].startswith("${") or not argv[index]:
        return None
    return Path(argv[index])


def load_sessions(path: Path) -> dict[str, Session]:
    """Read the per-session counters, dropping entries older than a week.

    Args:
        path: The state file.

    Returns:
        The sessions by id. A missing or damaged file gives an empty mapping.

    """
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError, json.JSONDecodeError:
        return {}
    if not isinstance(raw, dict):
        return {}
    cutoff = (datetime.now(tz=UTC) - STATE_MAX_AGE).isoformat()
    sessions: dict[str, Session] = {}
    for key, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        stops, last_fired = entry.get("stops"), entry.get("last_fired")
        updated = entry.get("updated")
        if (
            isinstance(stops, int)
            and isinstance(last_fired, int)
            and isinstance(updated, str)
            and updated >= cutoff
        ):
            sessions[str(key)] = Session(stops, last_fired, updated)
    return sessions


def save_sessions(path: Path, sessions: dict[str, Session]) -> bool:
    """Write the counters atomically.

    Args:
        path: The state file.
        sessions: The sessions by id.

    Returns:
        True when the file was written, False on any filesystem error.

    """
    payload = {
        key: {
            "stops": session.stops,
            "last_fired": session.last_fired,
            "updated": session.updated,
        }
        for key, session in sessions.items()
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
        ) as handle:
            handle.write(json.dumps(payload))
        Path(handle.name).replace(path)
    except OSError:
        return False
    return True


def append_log(path: Path, entry: dict[str, object]) -> None:
    """Append one JSON line and keep the file small.

    Args:
        path: The log file.
        entry: The counts and verdict to record. It never holds reply text.

    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size > LOG_MAX_BYTES:
            lines = path.read_text(encoding="utf-8").splitlines()[-LOG_KEEP_LINES:]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        return


def main(argv: list[str]) -> int:
    """Read a Stop event and print a note when the rules pass.

    Args:
        argv: The command line, after the script name.

    Returns:
        Always 0, so a failure here cannot keep a turn from ending.

    """
    try:
        payload = json.loads(sys.stdin.read())
    except json.JSONDecodeError:
        payload = None
    if not isinstance(payload, dict):
        print("tldr-gate: unreadable input, no check made", file=sys.stderr)
        return 0
    message = payload.get("last_assistant_message")
    if (
        payload.get("stop_hook_active") is True
        or os.environ.get(SWITCH_VAR, "").lower() == "off"
        or not isinstance(message, str)
    ):
        return 0

    data_dir = data_dir_from(argv)
    if data_dir is None:
        print("tldr-gate: no data directory, staying silent", file=sys.stderr)
        return 0

    min_words = read_int(MIN_WORDS_VAR, DEFAULT_MIN_WORDS)
    cooldown = read_int(COOLDOWN_VAR, DEFAULT_COOLDOWN)
    session_id = str(payload.get("session_id") or "unknown")

    sessions = load_sessions(data_dir / "state.json")
    previous = sessions.get(session_id, Session())
    stops = previous.stops + 1
    since = stops - previous.last_fired if previous.last_fired else None

    reply = inspect(message)
    result = verdict(
        reply,
        min_words=min_words,
        replies_since_note=since,
        cooldown=cooldown,
    )
    # Read the transcript only when a note would otherwise go out.
    if result == "fire" and is_delegated(payload.get("transcript_path")):
        result = "delegated"
    fired = result == "fire"

    now = datetime.now(tz=UTC).isoformat()
    sessions[session_id] = Session(stops, stops if fired else previous.last_fired, now)
    stored = save_sessions(data_dir / "state.json", sessions)
    append_log(
        data_dir / "tldr-gate.log",
        {
            "ts": now,
            "session": session_id[:8],
            "words": reply.words,
            "min_words": min_words,
            "verdict": result if stored or not fired else "unstored",
        },
    )
    if not (fired and stored):
        return 0

    output = {
        "hookSpecificOutput": {
            "hookEventName": "Stop",
            "additionalContext": note(reply.words, cooldown),
        },
    }
    try:
        print(json.dumps(output))
    except OSError as exc:
        print(f"tldr-gate: no note ({type(exc).__name__})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
