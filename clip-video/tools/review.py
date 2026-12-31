import json
from pathlib import Path


def _load_json(path: Path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


_UNIX_EPOCH_MIN = 1_000_000_000


def _clip_time(item: dict):
    for key in ("t", "start_time", "vod_offset", "timestamp", "start"):
        if item.get(key) is None:
            continue
        try:
            value = float(item[key])
        except (TypeError, ValueError):
            continue
        if value >= _UNIX_EPOCH_MIN:
            continue
        return value
    offset = item.get("videoOffsetTimeMsec")
    if offset is not None:
        try:
            return float(offset) / 1000.0
        except (TypeError, ValueError):
            return None
    return None


def replay_signals(replay_path: Path) -> list[dict]:
    payload = _load_json(replay_path)
    if payload is None:
        return []
    heatmap = payload.get("heatmap") if isinstance(payload, dict) else payload
    if not isinstance(heatmap, list) or not heatmap:
        return []
    bins = []
    for item in heatmap:
        if not isinstance(item, dict):
            continue
        start = float(item.get("start_time") or item.get("t") or 0.0)
        end_raw = item.get("end_time")
        end = float(end_raw) if end_raw is not None else start
        value = float(item.get("value") or 0.0)
        bins.append((start, end, value))
    if not bins:
        return []
    signals = []
    for index, (start, end, value) in enumerate(bins):
        left = bins[index - 1][2] if index > 0 else float("-inf")
        right = bins[index + 1][2] if index + 1 < len(bins) else float("-inf")
        if value >= left and value >= right and value > 0:
            signals.append({"t": (start + end) / 2.0, "kind": "most_replayed"})
    return signals


def clip_signals(clips_path: Path) -> list[dict]:
    payload = _load_json(clips_path)
    if payload is None:
        return []
    items = []
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        items = payload.get("entries") or payload.get("clips") or []
        if not items and payload.get("t") is not None:
            items = [payload]
    if not isinstance(items, list):
        return []
    signals = []
    for item in items:
        if not isinstance(item, dict):
            continue
        t = _clip_time(item)
        if t is None:
            continue
        signals.append({"t": t, "kind": "viewer_clip"})
    return signals


def marker_signals(meta: dict) -> list[dict]:
    if not isinstance(meta, dict):
        return []
    chapters = meta.get("chapters") or []
    if not isinstance(chapters, list):
        return []
    signals = []
    for chapter in chapters:
        if not isinstance(chapter, dict) or chapter.get("start_time") is None:
            continue
        try:
            t = float(chapter["start_time"])
        except (TypeError, ValueError):
            continue
        signals.append({"t": t, "kind": "marker"})
    return signals


def write_review_pack(work_dir: Path, candidates: list[dict], duration_s: float) -> Path:
    work_dir = Path(work_dir)
    items = []
    for candidate in candidates:
        peak = float(candidate.get("peak") or 0.0)
        item = dict(candidate)
        item["review_start"] = max(0.0, peak - 90.0)
        item["review_end"] = min(float(duration_s), peak + 90.0)
        item["keep"] = None
        item["why"] = ""
        items.append(item)
    path = work_dir / "review.json"
    path.write_text(json.dumps({"candidates": items}, indent=2), encoding="utf-8")
    return path
