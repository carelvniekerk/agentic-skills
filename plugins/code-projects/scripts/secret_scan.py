"""Find strings that look like credentials."""

# ruff: noqa: INP001

import hashlib
import re

PATTERNS = (
    rb"(?:AKIA|ASIA)[0-9A-Z]{16}",
    rb"gh[pousr]_[A-Za-z0-9]{36,}",
    rb"github_pat_[A-Za-z0-9_]{50,}",
    rb"sk-ant-[A-Za-z0-9_-]{20,}",
    rb"sk-(?:proj-)?[A-Za-z0-9_-]{40,}",
    rb"hf_[A-Za-z0-9]{30,}",
    rb"xox[abprs]-[A-Za-z0-9-]{10,}",
    rb"AIza[0-9A-Za-z_-]{35}",
    # The header alone is quoted in documentation, so key material must follow.
    rb"-{5}BEGIN [A-Z ]*PRIVATE KEY-{5}(?:\\n|\s)*[A-Za-z0-9+/=]{20,}",
)
# Transcripts are JSON lines, where a newline before a key is the two bytes `\n`.
START = rb"(?:(?<![A-Za-z0-9])|(?<=\\[ntr]))"
SECRET = re.compile(START + rb"(?:" + rb"|".join(PATTERNS) + rb")")


def matches(content: bytes) -> list[str]:
    """Identify the credentials in a file without keeping them.

    Args:
        content: The file content.

    Returns:
        A short hash of each distinct match, in order of first appearance.

    """
    found = (
        hashlib.sha256(m.group()).hexdigest()[:16] for m in SECRET.finditer(content)
    )
    return list(dict.fromkeys(found))
