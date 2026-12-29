"""Fingerprints of interview puzzles the skills have already used."""

from __future__ import annotations

import json
from pathlib import Path
import re

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def _normalize_key_part(value: str, field_name: str) -> str:
    cleaned = _NON_ALNUM_RE.sub("_", str(value).strip().lower()).strip("_")
    if not cleaned:
        raise ValueError(f"{field_name} must contain at least one alphanumeric character")
    return cleaned


def fingerprint_episode(track: str, archetype: str, topic_key: str) -> str:
    """Return a normalized lowercase episode fingerprint like 'finance:waterfall_bridge:ev_vs_equity'."""
    t = _normalize_key_part(track, "track")
    a = _normalize_key_part(archetype, "archetype")
    k = _normalize_key_part(topic_key, "topic_key")
    return f"{t}:{a}:{k}"


def load_log(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fingerprint_quant(cards: list[dict]) -> str:
    parts = [f"{card['id']}:{card['p_show_red']}" for card in cards]
    return "quant:" + ",".join(parts)


def fingerprint_finance(stock: int, strike: int, call: int, put: int) -> str:
    return f"finance:{stock},{strike},{call},{put}"


def fingerprint_coding(heights: list[int]) -> str:
    return "coding:" + ",".join(str(h) for h in heights)


def already_used(log: dict, fingerprint: str) -> bool:
    return any(row.get("fingerprint") == fingerprint for row in log.get("ideas", []))


def append_idea(path: Path, track: str, slug: str, fingerprint: str, source: str) -> None:
    log = load_log(path)
    log.setdefault("ideas", []).append(
        {"track": track, "slug": slug, "fingerprint": fingerprint, "source": source}
    )
    Path(path).write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
