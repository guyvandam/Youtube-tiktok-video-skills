import re
from pathlib import Path

from tools.paths import output_root


def slugify_name(channel: str, title: str) -> str:
    raw = f"{channel} {title}".lower()
    raw = re.sub(r"[^a-z0-9]+", "_", raw)
    return raw.strip("_")


def next_output_dir(channel: str, title: str, override: str | None = None) -> Path:
    if override:
        base = re.sub(r"[^a-z0-9]+", "_", override.lower()).strip("_")
    else:
        base = slugify_name(channel, title)
    candidate = output_root() / base
    if not candidate.exists():
        return candidate
    n = 2
    while True:
        sibling = output_root() / f"{base}_{n}"
        if not sibling.exists():
            return sibling
        n += 1
