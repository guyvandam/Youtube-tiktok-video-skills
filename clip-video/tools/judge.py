import re

# Unambiguous slur tokens. Ordinary swears stay allowed in audio.
_SLUR_TOKENS = frozenset({
    "nigger",
    "nigga",
    "niggas",
    "faggot",
    "fag",
    "retard",
    "retarded",
    "kike",
    "spic",
    "chink",
    "wetback",
    "tranny",
    "coon",
})

_TOKEN_RE = re.compile(r"[a-z0-9']+")
_MOST_OF_WINDOW = 0.5
_HOOK_WINDOW_S = 3.0
_MIN_DEAD_GAP_S = 2.5
_INTERIOR_MARGIN_S = 1.5

_STRONG_HOOK_RE = (
    re.compile(r"\?"),
    re.compile(
        r"\b(?:wait|no way|what the|stop|actually|the truth is|most people think|"
        r"biggest mistake|why\s+\w+|never\s+\w+|the real reason|here'?s why|"
        r"scammed|fired|cooked|bro|hold on|watch this|listen|oh my god)\b",
        re.IGNORECASE,
    ),
)
_NUMERIC_HOOK_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|percent|million|billion|thousand|times|hours|seconds|dollars|x)\b",
    re.IGNORECASE,
)
_WEAK_OPENING_RE = re.compile(
    r"^(?:(?:um|uh|ah|er|so\s+basically|okay\s+so|well\s+um|hey\s+guys|"
    r"welcome\s+back|hello\s+everyone|so\s+anyway)\b[\s,]*)",
    re.IGNORECASE,
)
_ALERT_PHRASE_RE = re.compile(
    r"\b(?:donated\s+\$?\d+|thank you for the (?:sub|resub|gifted|bits|donation|prime)|"
    r"just subscribed|resubscribed for \d+|gifted \d+ subs?|cheered \d+ bits?|"
    r"text to speech)\b",
    re.IGNORECASE,
)


def _overlaps(start_a: float, end_a: float, start_b: float, end_b: float) -> bool:
    return end_a > start_b and start_a < end_b


def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall(str(text or "").lower())


def _segment_speech_text(segment: dict) -> str:
    words = segment.get("words") or []
    word_bits = [str(item.get("word") or "").strip() for item in words]
    joined_words = " ".join(bit for bit in word_bits if bit)
    text = str(segment.get("text") or "").strip()
    return joined_words or text


def _overlapping_segments(transcript: dict, start: float, end: float) -> list[dict]:
    hits = []
    for segment in transcript.get("segments") or []:
        seg_start = float(segment.get("start") or 0.0)
        seg_end = float(segment.get("end") or 0.0)
        if _overlaps(seg_start, seg_end, start, end):
            hits.append(segment)
    return hits


def _speech_segments(segments: list[dict]) -> list[dict]:
    return [segment for segment in segments if _segment_speech_text(segment)]


def _clipped_span(segments: list[dict], start: float, end: float) -> float:
    if not segments:
        return 0.0
    first = min(max(start, float(segment.get("start") or 0.0)) for segment in segments)
    last = max(min(end, float(segment.get("end") or 0.0)) for segment in segments)
    return max(0.0, last - first)


def _honest_beat_s(speech: list[dict], start: float, end: float) -> float:
    duration = max(0.0, end - start)
    span = _clipped_span(speech, start, end)
    if duration and span >= _MOST_OF_WINDOW * duration:
        return duration
    return span


def _window_tokens(segments: list[dict]) -> list[str]:
    tokens = []
    for segment in segments:
        tokens.extend(_tokens(_segment_speech_text(segment)))
    return tokens


def _has_words_in_range(segments: list[dict], start: float, end: float) -> bool:
    for segment in segments:
        words = segment.get("words") or []
        timed_words = [
            word for word in words
            if word.get("start") is not None and word.get("end") is not None
        ]
        if timed_words:
            for word in timed_words:
                if not str(word.get("word") or "").strip():
                    continue
                if _overlaps(float(word["start"]), float(word["end"]), start, end):
                    return True
            continue
        if not _segment_speech_text(segment):
            continue
        seg_start = float(segment.get("start") or 0.0)
        seg_end = float(segment.get("end") or 0.0)
        if _overlaps(seg_start, seg_end, start, end):
            return True
    return False


def _speech_gap_s(speech: list[dict], start: float, end: float) -> float:
    intervals = []
    for segment in speech:
        left = max(start, float(segment.get("start") or 0.0))
        right = min(end, float(segment.get("end") or 0.0))
        if right > left:
            intervals.append((left, right))
    if len(intervals) < 2:
        return 0.0
    intervals.sort()
    longest = 0.0
    cursor = intervals[0][1]
    for left, right in intervals[1:]:
        longest = max(longest, left - cursor)
        cursor = max(cursor, right)
    return max(0.0, longest)


def _signals_only_gap_skim(candidate: dict) -> bool:
    signals = [str(item) for item in (candidate.get("signals") or [])]
    return bool(signals) and set(signals) == {"gap_skim"}


def score_opening_hook(transcript: dict, start: float, end: float) -> dict:
    """AutoClip-baseline Hook-First scorer for the opening ~3 seconds of a window."""
    hook_end = min(float(end), float(start) + _HOOK_WINDOW_S)
    segments = _overlapping_segments(transcript, float(start), hook_end)
    chunks: list[str] = []
    for seg in segments:
        words = seg.get("words") or []
        if words:
            for w in words:
                ws = float(w.get("start") or 0.0)
                we = float(w.get("end") or ws)
                if _overlaps(ws, we, float(start), hook_end):
                    tok = str(w.get("word") or "").strip()
                    if tok:
                        chunks.append(tok)
        else:
            txt = _segment_speech_text(seg)
            if txt:
                chunks.append(txt)
    opening = " ".join(chunks).strip()
    if not opening:
        return {"hook_delta": 0.0, "hook_flags": ["silent_opening"], "opening_text": ""}

    delta = 0.0
    flags: list[str] = []
    strong_hits = sum(1 for pat in _STRONG_HOOK_RE if pat.search(opening))
    has_num = bool(_NUMERIC_HOOK_RE.search(opening))
    if strong_hits >= 1:
        delta += 0.4 if strong_hits == 1 else 0.6
        flags.append("hook_first_boost")
    if has_num:
        delta += 0.2
        if "hook_first_boost" not in flags:
            flags.append("hook_first_boost")
    if _WEAK_OPENING_RE.search(opening) and strong_hits == 0:
        delta -= 0.7
        flags.append("weak_opening_penalty")
    delta = round(max(-0.9, min(0.8, delta)), 2)
    return {"hook_delta": delta, "hook_flags": flags, "opening_text": opening}


_COMMON_STOPWORDS = frozenset({
    "i", "you", "to", "the", "a", "an", "of", "on", "in", "it", "is", "are",
    "was", "be", "and", "or", "but", "so", "that", "this", "for", "with",
    "want", "like", "know", "just", "okay", "ok", "now", "what", "no", "yes",
    "yeah", "yep", "do", "doing", "go", "going", "get", "make", "one", "my",
    "your", "we", "they", "he", "she", "can", "will", "would", "should",
    "have", "has", "had", "not", "don't", "it's", "i'm", "that's", "there",
    "here", "then", "from", "all", "at", "by", "up", "out", "if", "me", "him",
    "little", "bit", "kind", "gonna", "really", "actually", "basically", "very",
    "um", "uh", "ah", "oh", "well", "right", "let", "look", "looks", "thing",
})


def _find_repeated_tts_spans(speech: list[dict], start: float, end: float) -> list[dict]:
    """Detect sustained repeated n-gram loops (typical viewer TTS donation spam) without flagging normal speech."""
    timed_tokens: list[tuple[float, float, str]] = []
    for seg in speech:
        words = seg.get("words") or []
        if words:
            for w in words:
                ws = float(w.get("start") or seg.get("start") or 0.0)
                we = float(w.get("end") or ws)
                if not _overlaps(ws, we, start, end):
                    continue
                for tok in _tokens(w.get("word") or ""):
                    timed_tokens.append((max(start, ws), min(end, we), tok))
        else:
            s_start = max(start, float(seg.get("start") or 0.0))
            s_end = min(end, float(seg.get("end") or s_start))
            toks = _tokens(_segment_speech_text(seg))
            if not toks:
                continue
            step = max(0.05, (s_end - s_start) / len(toks))
            for i, tok in enumerate(toks):
                timed_tokens.append((s_start + i * step, s_start + (i + 1) * step, tok))

    if len(timed_tokens) < 6:
        return []

    raw_ranges: list[tuple[float, float, str]] = []

    def _collect_ngram_clusters(n: int, min_repeats: int, min_content: int, min_density: float) -> None:
        seen: dict[tuple[str, ...], list[tuple[float, float, int]]] = {}
        for i in range(len(timed_tokens) - n + 1):
            gram = tuple(timed_tokens[i + k][2] for k in range(n))
            if len(set(gram)) < max(2, n - 1):
                continue
            content_words = [t for t in gram if len(t) >= 2 and t not in _COMMON_STOPWORDS]
            if len(content_words) < min_content:
                continue
            span = (timed_tokens[i][0], timed_tokens[i + n - 1][1], i)
            seen.setdefault(gram, []).append(span)

        for gram, spans in seen.items():
            if len(spans) < min_repeats:
                continue
            clusters: list[list[tuple[float, float, int]]] = [[spans[0]]]
            for item in spans[1:]:
                if item[0] - clusters[-1][-1][1] <= 8.0:
                    clusters[-1].append(item)
                else:
                    clusters.append([item])
            for cluster in clusters:
                if len(cluster) < min_repeats:
                    continue
                c_start = cluster[0][0]
                c_end = cluster[-1][1]
                c_dur = c_end - c_start
                tok_span = max(1, (cluster[-1][2] + n) - cluster[0][2])
                density = (len(cluster) * n) / tok_span
                if c_dur >= 3.5 and density >= min_density:
                    raw_ranges.append((c_start, c_end, " ".join(gram)))

    # 1. Sustained 3-word loop (3+ repeats, high density, >= 3.5s)
    _collect_ngram_clusters(n=3, min_repeats=3, min_content=2, min_density=0.45)
    # 2. Content-rich 4-word phrase repeated 2+ times tightly (>= 3 content words, >= 3.5s)
    _collect_ngram_clusters(n=4, min_repeats=2, min_content=3, min_density=0.30)

    if not raw_ranges:
        return []

    raw_ranges.sort()
    merged: list[dict] = []
    cur_s, cur_e, cur_phrase = raw_ranges[0]
    for s, e, phrase in raw_ranges[1:]:
        if s <= cur_e + 2.0:
            cur_e = max(cur_e, e)
        else:
            merged.append({
                "start": round(cur_s, 2),
                "end": round(cur_e, 2),
                "kind": "tts_donation_spam",
                "advisory": False,
                "reason": f"Repeated phrase '{cur_phrase}' (likely TTS donation/troll interruption).",
            })
            cur_s, cur_e, cur_phrase = s, e, phrase
    merged.append({
        "start": round(cur_s, 2),
        "end": round(cur_e, 2),
        "kind": "tts_donation_spam",
        "advisory": False,
        "reason": f"Repeated phrase '{cur_phrase}' (likely TTS donation/troll interruption).",
    })
    return merged


def detect_interruptions(transcript: dict, start: float, end: float) -> list[dict]:
    """Identify candidate mid-clip interruptions (TTS donation spam, alert phrases, long dead gaps)."""
    start = float(start)
    end = float(end)
    overlapping = _overlapping_segments(transcript, start, end)
    speech = _speech_segments(overlapping)
    found: list[dict] = []

    # 1. Repeated TTS / troll spam loops
    found.extend(_find_repeated_tts_spans(speech, start, end))

    # 2. Explicit donation / alert speech phrases
    for seg in speech:
        txt = _segment_speech_text(seg)
        if _ALERT_PHRASE_RE.search(txt):
            s = round(max(start, float(seg.get("start") or start)), 2)
            e = round(min(end, float(seg.get("end") or s)), 2)
            if e > s and not any(_overlaps(s, e, item["start"], item["end"]) for item in found):
                found.append({
                    "start": s,
                    "end": e,
                    "kind": "tts_donation_spam",
                    "advisory": False,
                    "reason": f"Alert/TTS phrase detected: '{txt[:60]}'",
                })

    # 3. Interior dead speech gaps >= 5.0s (advisory: verify picture/audio before cutting)
    intervals = sorted(
        (max(start, float(seg.get("start") or 0.0)), min(end, float(seg.get("end") or 0.0)))
        for seg in speech
        if min(end, float(seg.get("end") or 0.0)) > max(start, float(seg.get("start") or 0.0))
    )
    if len(intervals) >= 2:
        cursor = intervals[0][1]
        for left, right in intervals[1:]:
            gap = left - cursor
            if (
                gap >= _MIN_DEAD_GAP_S
                and cursor >= start + _INTERIOR_MARGIN_S
                and left <= end - _INTERIOR_MARGIN_S
            ):
                found.append({
                    "start": round(cursor, 2),
                    "end": round(left, 2),
                    "kind": "dead_gap",
                    "advisory": True,
                    "reason": f"{gap:.1f}s interior speech gap (verify active play vs. dead air).",
                })
            cursor = max(cursor, right)

    found.sort(key=lambda item: (item["start"], item["end"]))
    return found


def suggest_segments(
    start: float,
    end: float,
    interruptions: list[dict],
    min_segment_s: float = 2.0,
) -> list[list[float]]:
    """Compute clean stitched sub-segments excluding non-advisory interruptions."""
    start = float(start)
    end = float(end)
    cuts = sorted(
        (max(start, float(item["start"])), min(end, float(item["end"])))
        for item in (interruptions or [])
        if not item.get("advisory", True) and float(item["end"]) > float(item["start"])
    )
    if not cuts:
        return [[round(start, 2), round(end, 2)]]

    merged_cuts: list[tuple[float, float]] = [cuts[0]]
    for cs, ce in cuts[1:]:
        if cs <= merged_cuts[-1][1] + 0.25:
            merged_cuts[-1] = (merged_cuts[-1][0], max(merged_cuts[-1][1], ce))
        else:
            merged_cuts.append((cs, ce))

    segments: list[list[float]] = []
    cursor = start
    for cs, ce in merged_cuts:
        if cs - cursor >= min_segment_s:
            segments.append([round(cursor, 2), round(cs, 2)])
        cursor = max(cursor, ce)
    if end - cursor >= min_segment_s:
        segments.append([round(cursor, 2), round(end, 2)])
    return segments or [[round(start, 2), round(end, 2)]]


def suggest_tight_segments(
    start: float,
    end: float,
    interruptions: list[dict] | None = None,
    silence_spans: list[dict] | None = None,
    max_gap_s: float = 2.5,
    pad_s: float = 0.15,
    min_segment_s: float = 1.5,
) -> list[list[float]]:
    """Compute tight jump-cut segments excising TTS spam, alerts, AND any dead silence/stalls >= max_gap_s.

    Leaves ``pad_s`` seconds of breathing room around speech edges on dead-gap cuts so words are never clipped.
    """
    start = float(start)
    end = float(end)
    raw_cuts: list[tuple[float, float]] = []
    for item in interruptions or []:
        cs = max(start, float(item["start"]))
        ce = min(end, float(item["end"]))
        if ce <= cs:
            continue
        if not item.get("advisory", True):
            raw_cuts.append((cs, ce))
        elif item.get("kind") == "dead_gap" and (ce - cs) >= max_gap_s:
            inner_s = cs + pad_s
            inner_e = ce - pad_s
            if inner_e > inner_s + 0.5:
                raw_cuts.append((inner_s, inner_e))
    for span in silence_spans or []:
        cs = max(start, float(span["start"]))
        ce = min(end, float(span["end"]))
        if (ce - cs) >= max_gap_s:
            inner_s = cs + pad_s
            inner_e = ce - pad_s
            if inner_e > inner_s + 0.5:
                raw_cuts.append((inner_s, inner_e))

    if not raw_cuts:
        return [[round(start, 2), round(end, 2)]]

    raw_cuts.sort()
    merged: list[tuple[float, float]] = [raw_cuts[0]]
    for cs, ce in raw_cuts[1:]:
        if cs <= merged[-1][1] + 0.25:
            merged[-1] = (merged[-1][0], max(merged[-1][1], ce))
        else:
            merged.append((cs, ce))

    segments: list[list[float]] = []
    cursor = start
    for cs, ce in merged:
        if cs - cursor >= min_segment_s:
            segments.append([round(cursor, 2), round(cs, 2)])
        cursor = max(cursor, ce)
    if end - cursor >= min_segment_s:
        segments.append([round(cursor, 2), round(end, 2)])
    return segments or [[round(start, 2), round(end, 2)]]


def _compute_escalation_score(
    speech_density_wps: float,
    window_start: float,
    window_end: float,
    audio_peaks_list: list[dict] | None,
) -> float:
    """Score Clip-4-style high-pace escalating vocal energy (0.0 .. 0.6)."""
    score = 0.0
    if speech_density_wps >= 2.4:
        score += 0.25
    peaks = [
        p for p in (audio_peaks_list or [])
        if window_start <= float(p.get("t") or -1.0) <= window_end
    ]
    if not peaks:
        return round(score, 2)
    mid = (window_start + window_end) / 2.0
    strong_peaks = [p for p in peaks if p.get("strong")]
    if strong_peaks:
        # Extra confidence when the strong vocal climax lands in the second half (rising arc)
        score += 0.20 if any(float(p.get("t") or 0.0) >= mid for p in strong_peaks) else 0.12
    if len(peaks) >= 2:
        score += 0.15
    return round(min(0.6, score), 2)


def _cut_guidance(speech_gap_s: float, interruptions: list[dict], tight_segments: list[list[float]]) -> str:
    max_int_dur = max(
        (float(item.get("end") or 0.0) - float(item.get("start") or 0.0) for item in (interruptions or [])),
        default=0.0,
    )
    if speech_gap_s >= 12.0 or max_int_dur >= 12.0:
        return "macro_jump_warning"
    if len(tight_segments or []) > 1:
        return "micro_cut_recommended"
    return "clean_single_beat"


def validate_segment_coherence(
    segments: list[tuple[float, float]] | list[list[float]] | None,
) -> list[str]:
    """Warn loudly when multi-segment macro-jumps risk stitching disconnected scenes.

    - Warns whenever an excised gap > 12s while a single continuous sub-segment is already >= 28s
      (meaning that sub-segment can stand alone as an honest 30-75s beat without franken-stitching).
    - Warns whenever any excised gap exceeds 25s.
    """
    segs = list(segments or [])
    if len(segs) < 2:
        return []
    durs = [max(0.0, float(seg[1]) - float(seg[0])) for seg in segs]
    longest_seg = max(durs) if durs else 0.0
    warnings: list[str] = []
    for idx in range(len(segs) - 1):
        gap = max(0.0, float(segs[idx + 1][0]) - float(segs[idx][1]))
        if gap > 12.0 and longest_seg >= 28.0:
            warnings.append(
                f"Macro-jump gap of {gap:.1f}s between segments {idx + 1} and {idx + 2} "
                f"while a single continuous sub-segment is already {longest_seg:.1f}s (>= 28s). "
                "Prefer the standalone continuous beat instead of franken-stitching."
            )
        elif gap > 25.0:
            warnings.append(
                f"Large macro-jump gap of {gap:.1f}s (> 25s) between segments {idx + 1} and {idx + 2}; "
                "verify both halves form one tight Setup->Payoff pair."
            )
    return warnings


def prefill_window(
    candidate: dict,
    transcript: dict,
    silence_spans: list[dict] | None = None,
    audio_peaks_list: list[dict] | None = None,
) -> dict:
    start = float(candidate["start"])
    end = float(candidate["end"])
    overlapping = _overlapping_segments(transcript, start, end)
    speech = _speech_segments(overlapping)
    tokens = _window_tokens(speech)
    honest_s = _honest_beat_s(speech, start, end)
    speech_gap = _speech_gap_s(speech, start, end)
    speech_density_wps = round(len(tokens) / max(1.0, honest_s), 2) if tokens else 0.0
    opening_hook = score_opening_hook(transcript, start, end)
    interruptions = detect_interruptions(transcript, start, end)
    suggested = suggest_segments(start, end, interruptions)
    tight = suggest_tight_segments(start, end, interruptions, silence_spans=silence_spans)
    escalation_score = _compute_escalation_score(speech_density_wps, start, end, audio_peaks_list)
    window = dict(candidate)
    window.update({
        "start": start,
        "end": end,
        "honest_beat_s": honest_s,
        "opens_on_dead": (
            not _has_words_in_range(overlapping, start, start + 2.0)
            and _signals_only_gap_skim(candidate)
        ),
        "speech_gap_s": speech_gap,
        "dead_middle_s": float(candidate.get("dead_middle_s") or 0.0),
        "speech_density_wps": speech_density_wps,
        "escalation_score": escalation_score,
        "cut_guidance": _cut_guidance(speech_gap, interruptions, tight),
        "muted": not speech,
        "slur": any(token in _SLUR_TOKENS for token in tokens),
        "swear_joke_only": bool(candidate.get("swear_joke_only") or False),
        "needs_history": bool(candidate.get("needs_history") or False),
        "music_only_claimed": False,
        "opening_hook": opening_hook,
        "interruptions": interruptions,
        "suggested_segments": suggested,
        "tight_segments": tight,
    })
    return window
