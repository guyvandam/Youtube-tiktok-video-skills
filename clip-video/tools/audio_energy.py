import copy
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

_RED_STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can",
    "do", "for", "from", "had", "has", "have", "he", "her", "here", "him",
    "his", "i", "if", "in", "into", "is", "it", "its", "it's", "i'm", "just",
    "like", "me", "my", "of", "oh", "ok", "okay", "on", "or", "our", "out",
    "she", "so", "than", "that", "that's", "the", "their", "them", "then",
    "there", "they", "this", "to", "uh", "um", "up", "us", "was", "we",
    "were", "what", "when", "with", "would", "yeah", "you", "your", "you're",
})

_MASK_NORM = (
    ("f*cking", "fucking"),
    ("f*ck", "fuck"),
    ("sh*t", "shit"),
    ("b*tch", "bitch"),
)


def _norm_red_token(token: str) -> str:
    low = str(token or "").strip().lower()
    for masked, plain in _MASK_NORM:
        low = low.replace(masked, plain)
    return re.sub(r"[^a-z0-9']+", "", low)


def _phrase_tokens(text: str) -> list[str]:
    parts = re.split(r"[\s\-]+", str(text or "").strip())
    return [tok for tok in (_norm_red_token(part) for part in parts) if tok]


def _to_wav(audio_path: Path, wav_path: Path) -> Path:
    audio_path = Path(audio_path)
    if audio_path.suffix.lower() == ".wav":
        return audio_path
    subprocess.check_call(
        ["ffmpeg", "-y", "-i", str(audio_path), "-ac", "1", "-ar", "16000", str(wav_path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return wav_path


def _bandpass_fft(samples: np.ndarray, rate: int, low_hz: float = 300.0, high_hz: float = 3400.0) -> np.ndarray:
    spectrum = np.fft.rfft(samples)
    freqs = np.fft.rfftfreq(len(samples), d=1.0 / rate)
    spectrum[(freqs < low_hz) | (freqs > high_hz)] = 0
    return np.fft.irfft(spectrum, n=len(samples)).astype(np.float32)


def _voice_band(samples: np.ndarray, rate: int, low_hz: float = 300.0, high_hz: float = 3400.0) -> np.ndarray:
    if len(samples) == 0:
        return samples
    chunk_len = max(1, int(rate * 30))
    overlap = max(0, int(rate * 1))
    if overlap >= chunk_len:
        overlap = chunk_len // 2
    if len(samples) <= chunk_len:
        return _bandpass_fft(samples, rate, low_hz=low_hz, high_hz=high_hz)

    out = np.empty(len(samples), dtype=np.float32)
    hop = max(1, chunk_len - overlap)
    trim = overlap // 2
    start = 0
    while start < len(samples):
        end = min(len(samples), start + chunk_len)
        filtered = _bandpass_fft(samples[start:end], rate, low_hz=low_hz, high_hz=high_hz)
        left = 0 if start == 0 else min(trim, len(filtered))
        right = 0 if end == len(samples) else min(trim, max(0, len(filtered) - left))
        keep_to = len(filtered) - right
        out[start + left:start + keep_to] = filtered[left:keep_to]
        if end >= len(samples):
            break
        start += hop
    return out


def audio_peaks(audio_path: Path) -> list[dict]:
    audio_path = Path(audio_path)
    wav_path = audio_path.with_suffix(".scan.wav")
    source = _to_wav(audio_path, wav_path)
    with wave.open(str(source), "r") as fh:
        rate = fh.getframerate()
        frames = fh.readframes(fh.getnframes())
        width = fh.getsampwidth()
    if width != 2:
        raise ValueError("Expected 16-bit wav")
    samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    samples = _voice_band(samples, rate)
    hop = max(1, int(rate * 0.25))
    rms = []
    times = []
    for start in range(0, len(samples), hop):
        chunk = samples[start:start + hop]
        if len(chunk) == 0:
            continue
        rms.append(float(np.sqrt(np.mean(chunk * chunk))))
        times.append(start / rate)
    if not rms:
        return []
    values = np.array(rms)
    # Global calibration for real videos (>= 60s): prevent 2s silences from dropping
    # the local baseline below normal speaking volume and firing false audio peaks.
    use_global = len(values) >= 240
    global_p50 = 0.0
    global_p85 = 0.0
    global_p95 = 0.0
    if use_global:
        active = values[values > 200.0]
        if len(active) >= 40:
            global_p50 = float(np.percentile(active, 50))
            global_p85 = float(np.percentile(active, 85))
            global_p95 = float(np.percentile(active, 95))
    peaks = []
    window = 8
    for i, value in enumerate(values):
        left = max(0, i - window)
        local_baseline = float(np.median(values[left:i + 1])) or 1.0
        baseline = max(local_baseline, global_p50) if use_global else local_baseline
        min_peak = max(1000.0, global_p85) if use_global else 1000.0
        if value > 2.5 * baseline and value > min_peak:
            peak = {"t": times[i], "kind": "audio"}
            strong_floor = max(2500.0, global_p95) if use_global else 2500.0
            if value >= 4.0 * baseline and value > strong_floor:
                peak["strong"] = True
            peaks.append(peak)
    return peaks


def detect_audio_silences(
    audio_path: Path,
    start: float = 0.0,
    end: float | None = None,
    min_silence_s: float = 1.8,
    threshold_rms: float | None = None,
) -> list[dict]:
    """Detect true low-energy audio silence spans (no speech AND no loud game SFX)."""
    audio_path = Path(audio_path)
    wav_path = audio_path.with_suffix(".scan.wav")
    source = _to_wav(audio_path, wav_path)
    with wave.open(str(source), "r") as fh:
        rate = fh.getframerate()
        frames = fh.readframes(fh.getnframes())
        width = fh.getsampwidth()
    if width != 2:
        raise ValueError("Expected 16-bit wav")
    samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    if len(samples) == 0 or rate <= 0:
        return []
    total_dur = len(samples) / float(rate)
    win_start = max(0.0, float(start))
    win_end = total_dur if end is None else min(total_dur, float(end))
    if win_end <= win_start:
        return []

    hop = max(1, int(rate * 0.1))
    s_idx = int(win_start * rate)
    e_idx = int(win_end * rate)
    segment = samples[s_idx:e_idx]
    if len(segment) < hop:
        return []

    rms_vals = []
    for pos in range(0, len(segment) - hop + 1, hop):
        chunk = segment[pos : pos + hop]
        rms_vals.append(float(np.sqrt(np.mean(chunk * chunk))))
    if not rms_vals:
        return []

    arr = np.array(rms_vals, dtype=np.float32)
    if threshold_rms is None:
        active = arr[arr > 150.0]
        if len(active) > 0:
            p50 = float(np.percentile(active, 50))
            thresh = max(180.0, min(650.0, p50 * 0.22))
        else:
            thresh = 200.0
    else:
        thresh = float(threshold_rms)

    spans: list[dict] = []
    run_start: int | None = None
    step_s = hop / float(rate)
    for idx, val in enumerate(rms_vals):
        if val <= thresh:
            if run_start is None:
                run_start = idx
        else:
            if run_start is not None:
                dur = (idx - run_start) * step_s
                if dur >= min_silence_s:
                    sp_s = win_start + run_start * step_s
                    sp_e = win_start + idx * step_s
                    spans.append({
                        "start": round(sp_s, 2),
                        "end": round(sp_e, 2),
                        "duration": round(sp_e - sp_s, 2),
                    })
                run_start = None
    if run_start is not None:
        dur = (len(rms_vals) - run_start) * step_s
        if dur >= min_silence_s:
            sp_s = win_start + run_start * step_s
            sp_e = win_start + len(rms_vals) * step_s
            spans.append({
                "start": round(sp_s, 2),
                "end": round(sp_e, 2),
                "duration": round(sp_e - sp_s, 2),
            })
    return spans


def annotate_scream_captions(
    media_path: Path,
    caption_lines: list[dict],
    ratio_threshold: float = 1.85,
    min_rms: float = 2000.0,
    red_phrases: list[str] | None = None,
    max_phrases: int = 3,
) -> list[dict]:
    """Tag top viral/yelled caption sub-sentences with ``scream=True``.

    Two modes:
    1. **Editorial override (`red_phrases`)**: matches up to ``max_phrases`` (default 3)
       normalized phrases across contiguous caption words/lines (even across line breaks)
       and highlights only those sub-sentences.
    2. **Automatic phrase-level fallback**: scores whole 1-2 line phrases by voice-band RMS
       + upper vocal formant (1000-3400Hz) energy + content-word density, filters out
       stopword/filler-only lines (e.g. ``on``, ``the``, ``it``), and caps highlights to
       the top ``max_phrases`` (default 3) separated by >= 3.0s.
    """
    annotated = copy.deepcopy(list(caption_lines or []))
    if not annotated:
        return annotated
    cap = max(1, int(max_phrases))

    cleaned_phrases = [str(p or "").strip() for p in (red_phrases or []) if str(p or "").strip()]
    if cleaned_phrases:
        # Build a flat token index across contiguous caption lines so multi-line splits
        # and hyphenated tokens (e.g. "low-key" vs "low key") match cleanly
        flat: list[tuple[int, int | None, str]] = []
        for l_idx, line in enumerate(annotated):
            words = line.get("words") or []
            if words:
                for w_idx, word in enumerate(words):
                    for tok in _phrase_tokens(word.get("word") or ""):
                        flat.append((l_idx, w_idx, tok))
            else:
                for tok in _phrase_tokens(line.get("text") or ""):
                    flat.append((l_idx, None, tok))

        flat_toks = [item[2] for item in flat]
        for phrase in cleaned_phrases[:cap]:
            p_toks = _phrase_tokens(phrase)
            if not p_toks or len(p_toks) > len(flat_toks):
                continue
            plen = len(p_toks)
            for pos in range(len(flat_toks) - plen + 1):
                if flat_toks[pos : pos + plen] == p_toks:
                    touched_lines: set[int] = set()
                    for l_idx, w_idx, _ in flat[pos : pos + plen]:
                        touched_lines.add(l_idx)
                        if w_idx is not None:
                            annotated[l_idx]["words"][w_idx]["scream"] = True
                        else:
                            annotated[l_idx]["scream"] = True
                    for l_idx in touched_lines:
                        words = annotated[l_idx].get("words") or []
                        if not words or all(w.get("scream") for w in words):
                            annotated[l_idx]["scream"] = True
                    break
        return annotated

    media_path = Path(media_path)
    if not media_path.exists():
        return annotated

    def _read_raw_samples(src_path: Path) -> tuple[np.ndarray, int] | None:
        if src_path.suffix.lower() == ".wav":
            with wave.open(str(src_path), "r") as fh:
                rate = fh.getframerate()
                frames = fh.readframes(fh.getnframes())
                width = fh.getsampwidth()
            if width != 2 or rate <= 0:
                return None
            return np.frombuffer(frames, dtype=np.int16).astype(np.float32), rate
        with tempfile.TemporaryDirectory(prefix="clip_scream_") as tmpdir:
            tmp_wav = Path(tmpdir) / "clip.wav"
            try:
                subprocess.check_call(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(src_path),
                        "-vn", "-ac", "1", "-ar", "16000", str(tmp_wav),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception:
                return None
            if not tmp_wav.exists() or tmp_wav.stat().st_size < 64:
                return None
            with wave.open(str(tmp_wav), "r") as fh:
                rate = fh.getframerate()
                frames = fh.readframes(fh.getnframes())
                width = fh.getsampwidth()
            if width != 2 or rate <= 0:
                return None
            return np.frombuffer(frames, dtype=np.int16).astype(np.float32), rate

    loaded = _read_raw_samples(media_path)
    if loaded is None:
        return annotated
    raw_samples, rate = loaded
    if len(raw_samples) == 0:
        return annotated

    samples = _voice_band(raw_samples, rate, low_hz=300.0, high_hz=3400.0)
    hi_samples = _voice_band(raw_samples, rate, low_hz=1000.0, high_hz=3400.0)

    hop = max(1, int(rate * 0.1))
    frame_vb = [
        float(np.sqrt(np.mean(samples[pos : pos + hop] ** 2)))
        for pos in range(0, len(samples) - hop + 1, hop)
    ]
    frame_hi = [
        float(np.sqrt(np.mean(hi_samples[pos : pos + hop] ** 2)))
        for pos in range(0, len(hi_samples) - hop + 1, hop)
    ]
    if not frame_vb:
        return annotated
    arr_vb = np.array(frame_vb, dtype=np.float32)
    arr_hi = np.array(frame_hi, dtype=np.float32)
    active_mask = arr_vb > 250.0
    if int(np.sum(active_mask)) < 5:
        return annotated
    active_vb = arr_vb[active_mask]
    active_hi = arr_hi[active_mask]
    clip_p50 = float(np.percentile(active_vb, 50))
    clip_p92 = float(np.percentile(active_vb, 92))
    clip_p96 = float(np.percentile(active_vb, 96))
    clip_max = float(np.max(active_vb))
    hi_p50 = float(np.percentile(active_hi, 50))
    # Guard against uniform/constant synthetic sine waves in tests
    if clip_p50 <= 0.0 or clip_max <= clip_p50 * 1.35:
        return annotated

    rms_floor = max(float(min_rms), clip_p50 * float(ratio_threshold))
    compressed_floor = max(float(min_rms), clip_p50 * 1.50, clip_p92)

    def _span_peak_rms(sig: np.ndarray, t0: float, t1: float) -> float:
        i0 = max(0, int(round(float(t0) * rate)))
        i1 = min(len(sig), int(round(float(t1) * rate)))
        if i1 <= i0:
            i1 = min(len(sig), i0 + max(1, int(rate * 0.05)))
        if i1 <= i0:
            return 0.0
        seg = sig[i0:i1]
        if len(seg) <= hop:
            return float(np.sqrt(np.mean(seg * seg)))
        step = max(1, hop // 2)
        best = 0.0
        for pos in range(0, len(seg) - hop + 1, step):
            chunk = seg[pos : pos + hop]
            val = float(np.sqrt(np.mean(chunk * chunk)))
            if val > best:
                best = val
        return best

    def _is_scream(t0: float, t1: float) -> tuple[bool, float, float]:
        pk_vb = _span_peak_rms(samples, t0, t1)
        pk_hi = _span_peak_rms(hi_samples, t0, t1)
        if pk_vb < float(min_rms):
            return False, pk_vb, pk_hi
        if pk_vb >= rms_floor:
            return True, pk_vb, pk_hi
        if pk_vb >= compressed_floor:
            if pk_vb >= clip_p96 or (hi_p50 > 120.0 and pk_hi >= hi_p50 * 2.25):
                return True, pk_vb, pk_hi
        return False, pk_vb, pk_hi

    # Score candidate content-bearing lines (filtering out stopword/filler-only lines)
    qualifying: list[dict] = []
    for idx, line in enumerate(annotated):
        words = line.get("words") or []
        if words:
            toks = [_norm_red_token(w.get("word") or "") for w in words]
            toks = [t for t in toks if t]
        else:
            toks = _phrase_tokens(line.get("text") or "")
        if not toks:
            continue
        content_toks = [t for t in toks if len(t) >= 2 and t not in _RED_STOPWORDS]
        if not content_toks:
            continue
        ls = float(line.get("start") or (words[0].get("start") if words else 0.0) or 0.0)
        le = float(line.get("end") or (words[-1].get("end") if words else ls + 0.3) or (ls + 0.3))
        fired, pk_vb, pk_hi = _is_scream(ls, le)
        if not fired and words:
            for w in words:
                wtok = _norm_red_token(w.get("word") or "")
                if len(wtok) < 2 or wtok in _RED_STOPWORDS:
                    continue
                ws = float(w.get("start") or ls)
                we = float(w.get("end") or ws + 0.15)
                wfired, wvb, whi = _is_scream(ws, we)
                if wfired:
                    fired = True
                    pk_vb = max(pk_vb, wvb)
                    pk_hi = max(pk_hi, whi)
        if fired:
            qualifying.append({
                "idx": idx,
                "start": ls,
                "end": le,
                "pk_vb": pk_vb,
                "pk_hi": pk_hi,
                "density": len(content_toks) / max(1, len(toks)),
            })

    if not qualifying:
        return annotated

    # Group adjacent/overlapping qualifying lines (<= 0.65s gap, max 2 lines) into sub-sentences
    clusters: list[dict] = []
    for item in qualifying:
        if (
            clusters
            and len(clusters[-1]["items"]) < 2
            and (item["start"] - clusters[-1]["end"]) <= 0.65
        ):
            clusters[-1]["items"].append(item)
            clusters[-1]["end"] = max(clusters[-1]["end"], item["end"])
            clusters[-1]["pk_vb"] = max(clusters[-1]["pk_vb"], item["pk_vb"])
            clusters[-1]["pk_hi"] = max(clusters[-1]["pk_hi"], item["pk_hi"])
        else:
            clusters.append({
                "items": [item],
                "start": item["start"],
                "end": item["end"],
                "pk_vb": item["pk_vb"],
                "pk_hi": item["pk_hi"],
            })

    for cluster in clusters:
        avg_density = sum(it["density"] for it in cluster["items"]) / len(cluster["items"])
        vb_ratio = cluster["pk_vb"] / max(1.0, clip_p50)
        hi_ratio = cluster["pk_hi"] / max(1.0, hi_p50) if hi_p50 > 0 else 0.0
        cluster["score"] = vb_ratio + 0.35 * hi_ratio + 0.25 * avg_density

    clusters.sort(key=lambda c: c["score"], reverse=True)
    selected: list[dict] = []
    min_gap_s = 3.0
    for cluster in clusters:
        if len(selected) >= cap:
            break
        if any(
            not (cluster["start"] >= prev["end"] + min_gap_s or cluster["end"] + min_gap_s <= prev["start"])
            for prev in selected
        ):
            continue
        selected.append(cluster)

    for cluster in selected:
        intensity = round(cluster["pk_vb"] / max(1.0, clip_p50), 2)
        for item in cluster["items"]:
            line = annotated[item["idx"]]
            line["scream"] = True
            line["intensity"] = intensity
            for word in line.get("words") or []:
                word["scream"] = True
                word["intensity"] = intensity
    return annotated
