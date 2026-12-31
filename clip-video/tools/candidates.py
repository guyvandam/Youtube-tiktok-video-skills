SIGNAL_WEIGHTS = {
    "viewer_clip": 3.0,
    "chat": 2.5,
    "most_replayed": 2.0,
    "audio": 1.5,
    "transcript": 1.5,
    "marker": 1.0,
    "frames": 0.5,
    "gap_skim": 0.5,
}

_AUDIENCE_KINDS = frozenset({"viewer_clip", "chat", "most_replayed"})
_REACTION_KINDS = frozenset({"audio", "transcript"})
_NOMINATION_MIN_SCORE = 2.0


def score_cluster(cluster: list[dict]) -> float:
    kinds = {item["kind"] for item in cluster}
    score = sum(SIGNAL_WEIGHTS.get(kind, 0.5) for kind in kinds)
    if any(item.get("kind") == "audio" and item.get("strong") for item in cluster):
        score += 0.5
    if {"audio", "transcript"} <= kinds:
        score += 1.0
    if (kinds & _AUDIENCE_KINDS) and (kinds & _REACTION_KINDS):
        score += 1.0
    # Continuous tie-breaker for sustained multi-hit reaction clusters
    extra_hits = max(0, len(cluster) - len(kinds))
    if extra_hits > 0:
        score += min(0.45, extra_hits * 0.05)
    return round(score, 2)


def deduplicate_candidates(candidates: list[dict], min_peak_gap_s: float = 40.0) -> list[dict]:
    """Greedy NMS: drop lower-scoring candidates whose peak sits within min_peak_gap_s of a stronger peak."""
    ordered = sorted(candidates, key=lambda item: (-float(item.get("score") or 0.0), float(item.get("peak") or 0.0)))
    kept: list[dict] = []
    for cand in ordered:
        peak = float(cand.get("peak") or 0.0)
        if any(abs(peak - float(other.get("peak") or 0.0)) < min_peak_gap_s for other in kept):
            continue
        kept.append(cand)
    return kept


def rerank_prefilled_candidates(prefilled: list[dict]) -> list[dict]:
    """Adjust watch-order ranking using opening hook strength, speech continuity, and dead-air penalties."""
    ranked: list[dict] = []
    for item in prefilled or []:
        row = dict(item)
        base = float(row.get("score") or 0.0)
        is_gap_skim = set(row.get("signals") or []) == {"gap_skim"}
        if is_gap_skim:
            row["editorial_score"] = round(base, 2)
            ranked.append(row)
            continue
        hook_delta = float((row.get("opening_hook") or {}).get("hook_delta") or 0.0)
        speech_gap = float(row.get("speech_gap_s") or 0.0)
        tight_segs = row.get("tight_segments") or []
        win_dur = max(1.0, float(row.get("end") or 0.0) - float(row.get("start") or 0.0))
        kept_dur = (
            sum(max(0.0, float(seg[1]) - float(seg[0])) for seg in tight_segs)
            if tight_segs
            else win_dur
        )
        dead_air_s = max(0.0, win_dur - kept_dur)
        continuity_bonus = 0.0
        if tight_segs and len(tight_segs) <= 2 and dead_air_s < 5.0 and speech_gap < 4.0:
            continuity_bonus = 0.35
        penalty = 0.0
        if row.get("muted"):
            penalty += 3.0
        else:
            if speech_gap >= 15.0:
                penalty += 1.5
            elif speech_gap >= 8.0:
                penalty += 0.8
            if len(tight_segs) >= 5 or dead_air_s >= 20.0:
                penalty += 0.9
            elif len(tight_segs) >= 3 or dead_air_s >= 10.0:
                penalty += 0.45
        escalation = float(row.get("escalation_score") or 0.0)
        row["editorial_score"] = round(
            max(0.0, base + hook_delta + continuity_bonus + escalation - penalty), 2
        )
        ranked.append(row)
    signal_rows = [r for r in ranked if set(r.get("signals") or []) != {"gap_skim"}]
    skim_rows = [r for r in ranked if set(r.get("signals") or []) == {"gap_skim"}]
    signal_rows.sort(key=lambda r: (-float(r["editorial_score"]), float(r.get("peak") or 0.0)))
    return signal_rows + skim_rows


def merge_candidates(signals: list[dict], duration_s: float, min_peak_gap_s: float = 40.0) -> list[dict]:
    ordered = sorted(signals, key=lambda s: s["t"])
    clusters: list[list[dict]] = []
    for signal in ordered:
        if clusters and signal["t"] - clusters[-1][-1]["t"] <= 8.0:
            clusters[-1].append(signal)
        else:
            clusters.append([signal])
    merged = []
    for cluster in clusters:
        kinds = sorted({item["kind"] for item in cluster})
        score = score_cluster(cluster)
        if score < _NOMINATION_MIN_SCORE:
            continue
        peak = sum(item["t"] for item in cluster) / len(cluster)
        merged.append({
            "start": max(0.0, peak - 30.0),
            "end": min(duration_s, peak + 45.0),
            "peak": peak,
            "signals": kinds,
            "score": score,
            "hit_count": len(cluster),
        })
    merged.sort(key=lambda item: (-item["score"], item["peak"]))
    return deduplicate_candidates(merged, min_peak_gap_s=min_peak_gap_s)


def skim_gaps(candidates: list[dict], duration_s: float, gap_s: float = 90.0) -> list[dict]:
    chronological = sorted(candidates, key=lambda c: c["peak"])
    points = [0.0] + [c["peak"] for c in chronological] + [duration_s]
    extra = []
    for left, right in zip(points, points[1:]):
        if right - left > gap_s:
            peak = (left + right) / 2.0
            extra.append({
                "start": max(0.0, peak - 30.0),
                "end": min(duration_s, peak + 45.0),
                "peak": peak,
                "signals": ["gap_skim"],
                "score": SIGNAL_WEIGHTS["gap_skim"],
            })
    ranked = sorted(candidates, key=lambda item: (-item["score"], item["peak"]))
    return ranked + extra


def resolve_overlap(keeps: list[dict]) -> list[dict]:
    kept = []
    for item in sorted(keeps, key=lambda k: k["score"], reverse=True):
        overlap = False
        for other in kept:
            inter = max(0.0, min(item["end"], other["end"]) - max(item["start"], other["start"]))
            union = max(item["end"], other["end"]) - min(item["start"], other["start"])
            if union and inter / union > 0.5:
                overlap = True
                break
        if not overlap:
            kept.append(item)
    return kept
