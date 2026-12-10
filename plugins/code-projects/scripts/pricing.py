"""Turn token rows into dollars at API list prices."""

# ruff: noqa: INP001

import json
import re
from pathlib import Path

PRICES = Path(__file__).with_name("prices.json")


def load() -> dict:
    """Read the dated price table.

    Returns:
        The table as stored.

    """
    return json.loads(PRICES.read_text())


def cost(row: dict, table: dict) -> float | None:
    """Price one request.

    Args:
        row: A request row from `usage`.
        table: The price table.

    Returns:
        The cost in dollars, or None when the model has no price.

    """
    name = re.sub(r"(-\d{8})?(\[1m\])?$", "", row["model"])
    price = table["models"].get(name)
    if price is None:
        return None
    count = row["tokens"]
    long = price.get("long")
    prompt = sum(count.values()) - count["output"]
    rates = long if long and prompt > long["over"] else price
    total = sum(count[kind] * rates[kind] for kind in count) / 1_000_000
    if row.get("speed") == "fast":
        total *= price.get("fast", 1)
    if row.get("geo") == "us" and price["geo"]:
        total *= table["geo_us"]
    return total + row.get("searches", 0) * table["web_search_per_1000"] / 1000
