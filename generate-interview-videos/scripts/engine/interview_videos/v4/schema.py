"""Typed episode and timeline manifest dataclasses for Interview Videos v4."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass
class SfxTrigger:
    """Declarative sound effect trigger relative to a cue or sub-beat anchor."""

    kind: str
    offset: float = 0.0
    gain_db: float = -10.0
    anchor: str | None = None


@dataclass
class WordMark:
    """Word-level speech timestamp relative to the start of a cue."""

    word: str
    start: float
    end: float


@dataclass
class CueSpec:
    """Author-level narration cue specification before TTS timing resolution."""

    id: str
    scene: str
    text: str
    style: str = "explain"
    pause_after: float = 0.18
    keywords: dict[str, str] = field(default_factory=dict)
    sfx: list[SfxTrigger] = field(default_factory=list)
    stage_state: dict[str, Any] = field(default_factory=dict)
    subtitle: str = ""


@dataclass
class EpisodeSpec:
    """Author-level episode definition for any Quant, Finance, or Coding track."""

    slug: str
    track: str
    title: str
    badge: str
    has_host: bool
    host_persona: str | None
    cues: list[CueSpec]
    payload: dict[str, Any]
    cover: dict[str, Any] = field(default_factory=dict)


@dataclass
class TimelineCue:
    """Resolved narration cue with exact start/end timestamps and word alignment."""

    id: str
    scene: str
    text: str
    style: str
    start: float
    speech_end: float
    end: float
    pause_duration: float
    words: list[WordMark]
    sub_beats: dict[str, float]
    sfx: list[SfxTrigger]
    stage_state: dict[str, Any]
    subtitle: str = ""


@dataclass
class TimelineManifest:
    """Complete deterministic render manifest consumed by the HTML/JS stage."""

    slug: str
    track: str
    title: str
    fps: int
    width: int
    height: int
    duration: float
    has_host: bool
    host_persona: str | None
    cues: list[TimelineCue]
    lip_sync: list[float]
    sfx_events: list[dict[str, Any]]
    payload: dict[str, Any]
    badge: str = ""
    cover: dict[str, Any] = field(default_factory=dict)


def manifest_to_dict(manifest: TimelineManifest) -> dict[str, Any]:
    """Convert a TimelineManifest dataclass tree into a JSON-serializable dict."""
    return asdict(manifest)


def write_manifest(manifest: TimelineManifest, path: Path) -> None:
    """Serialize a TimelineManifest to pretty UTF-8 JSON on disk."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = manifest_to_dict(manifest)
    out_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
