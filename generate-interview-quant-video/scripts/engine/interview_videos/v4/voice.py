"""Local voice synthesis (Kokoro-82M / Edge TTS), 60 Hz RMS lip-sync, and PCM/WordBoundary timing."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

from interview_videos.v4.schema import CueSpec, TimelineCue, WordMark

VOICE_SR = 24000
DEFAULT_VOICE = "0.6*am_michael+0.4*am_puck"
EDGE_DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"

# Per-cue delivery profiles: (speech_speed, gain_db). Never uses global atempo warping.
STYLE_PROFILES: dict[str, tuple[float, float]] = {
    "hook": (1.10, 1.0),
    "explain": (1.05, 0.0),
    "twist": (1.02, 0.5),
    "outro": (1.05, 1.0),
}

_KOKORO_PIPELINE_CACHE: dict[tuple[str, str], Any] = {}
_WHITESPACE_RE = re.compile(r"\s+")
_EM_EN_DOUBLE_DASH_RE = re.compile(r"\s*(?:[—–]|-{2,})\s*")
_STANDALONE_HYPHEN_RE = re.compile(r"(?:^|\s+)-(?=\s+|$)")
_MULTI_COMMA_RE = re.compile(r"\s*,\s*(?:,\s*)+")
_PUNCT_COMMA_RE = re.compile(r"([.!?;:])\s*,\s*")
_SPACE_BEFORE_COMMA_RE = re.compile(r"\s+,")
_COMMA_SPACE_RE = re.compile(r",\s*")
_WRAP_QUOTES = "\"'“”‘’"
_TRAIL_STRIP = ".,!?;:\"'“”‘’…"


def normalize_spoken_punctuation(text: str) -> str:
    """Normalize dashes/hyphens into clean comma pauses while preserving compound words.

    Replaces em-dashes (—), en-dashes (–), double-hyphens (--), and spaced/standalone
    hyphens (' - ', leading '- ', trailing ' -') with ', ' while preserving single hyphens
    inside compound words like 'trade-off', 'risk-free', 'one-year', and 'downside-only'.
    """
    if not text:
        return ""

    out = _EM_EN_DOUBLE_DASH_RE.sub(", ", text)
    out = _STANDALONE_HYPHEN_RE.sub(", ", out)
    out = _PUNCT_COMMA_RE.sub(r"\1 ", out)
    out = _MULTI_COMMA_RE.sub(", ", out)
    out = _SPACE_BEFORE_COMMA_RE.sub(",", out)
    out = _COMMA_SPACE_RE.sub(", ", out)
    out = _WHITESPACE_RE.sub(" ", out).strip()
    if out.startswith(","):
        out = out.lstrip(", ").strip()
    if out.endswith(",") and not text.rstrip().endswith(","):
        out = out.rstrip(", ").strip()
    return out


def _get_kokoro_pipeline(lang_code: str = "a", repo_id: str = "hexgrad/Kokoro-82M") -> Any:
    """Lazily load and cache the local Kokoro KPipeline (offline-first)."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    cache_key = (lang_code, repo_id)
    if cache_key in _KOKORO_PIPELINE_CACHE:
        return _KOKORO_PIPELINE_CACHE[cache_key]

    import torch
    from kokoro import KPipeline

    torch.set_num_threads(4)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    pipe = KPipeline(lang_code=lang_code, repo_id=repo_id, device=device)
    _KOKORO_PIPELINE_CACHE[cache_key] = pipe
    return pipe


def _resolve_kokoro_voice(pipeline: Any, voice_spec: str) -> Any:
    """Resolve a single Kokoro voice name or weighted blend like '0.6*am_michael+0.4*am_puck'."""
    if not isinstance(voice_spec, str):
        return voice_spec

    spec = voice_spec.strip()
    if not spec:
        raise ValueError("voice_spec must be a non-empty string")

    parts = [p.strip() for p in spec.split("+")]
    if any(not p for p in parts):
        raise ValueError(f"Invalid voice specification: {voice_spec!r}")

    if len(parts) == 1 and "*" not in parts[0]:
        return pipeline.load_single_voice(parts[0])

    terms: list[tuple[float, str]] = []
    for part in parts:
        if "*" in part:
            w_str, name = part.split("*", 1)
            try:
                weight = float(w_str.strip())
            except ValueError as exc:
                raise ValueError(f"Invalid voice weight in {part!r}") from exc
            name = name.strip()
        else:
            weight = 1.0
            name = part

        if not name:
            raise ValueError(f"Missing voice name in {part!r}")
        if weight <= 0.0:
            raise ValueError(f"Voice weight must be positive in {part!r}")
        terms.append((weight, name))

    acc = None
    total_weight = 0.0
    for weight, name in terms:
        pack = pipeline.load_single_voice(name)
        scaled = pack * weight
        acc = scaled if acc is None else (acc + scaled)
        total_weight += weight

    return acc / total_weight


def _trim_silence_with_offset(
    arr: np.ndarray,
    thresh: float = 0.004,
    pad_samples: int = 360,
) -> tuple[np.ndarray, int]:
    """Trim leading/trailing silence and return (trimmed_pcm, leading_trim_samples)."""
    data = np.asarray(arr, dtype=np.float32).reshape(-1)
    if data.size == 0:
        return data.copy(), 0

    idx = np.flatnonzero(np.abs(data) > thresh)
    if idx.size == 0:
        return data.copy(), 0

    start = max(0, int(idx[0]) - int(pad_samples))
    end = min(data.size, int(idx[-1]) + 1 + int(pad_samples))
    trimmed = data[start:end].copy()

    taper = min(240, trimmed.size // 2)
    if taper > 1:
        ramp = (0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, taper, endpoint=True)))).astype(np.float32)
        trimmed[:taper] *= ramp
        trimmed[-taper:] *= ramp[::-1]

    return trimmed, start


def _trim_silence(
    arr: np.ndarray,
    thresh: float = 0.004,
    pad_samples: int = 360,
) -> np.ndarray:
    """Trim leading/trailing silence below thresh with pad_samples margin and 240-sample edge taper."""
    trimmed, _ = _trim_silence_with_offset(arr, thresh=thresh, pad_samples=pad_samples)
    return trimmed


def compute_lip_sync_envelope(pcm: np.ndarray, sr: int, fps: int = 60) -> list[float]:
    """Compute a 60 Hz smoothed RMS lip-sync envelope in [0.0, 1.0] rounded to 3 decimals.

    Windowed RMS at 1/fps hop, normalized by the 95th percentile of active frames (> 0.01),
    noise-gated (< 0.04 -> 0.0), smoothed with fast attack (0.65) and medium release (0.35),
    and clipped to [0.0, 1.0]. Output length equals round(len(pcm) / sr * fps).
    """
    if sr <= 0 or fps <= 0:
        raise ValueError(f"sr and fps must be positive, got sr={sr}, fps={fps}")

    arr = np.asarray(pcm, dtype=np.float64)
    if arr.ndim == 2:
        mono = np.mean(arr, axis=1)
    else:
        mono = arr.reshape(-1)

    n_samples = mono.shape[0]
    n_frames = int(round(n_samples / sr * fps))
    if n_frames <= 0:
        return []

    rms = np.zeros(n_frames, dtype=np.float64)
    for i in range(n_frames):
        s = int(round(i * sr / fps))
        e = int(round((i + 1) * sr / fps))
        s = min(max(0, s), n_samples)
        e = min(max(s, e), n_samples)
        if e > s:
            seg = mono[s:e]
            rms[i] = float(np.sqrt(np.mean(seg * seg)))

    active = rms[rms > 0.01]
    if active.size > 0:
        p95 = float(np.percentile(active, 95))
        norm = (rms / p95) if p95 > 0.0 else np.zeros_like(rms)
    else:
        norm = np.zeros_like(rms)

    norm[norm < 0.04] = 0.0
    norm = np.clip(norm, 0.0, 1.0)

    out: list[float] = []
    prev = 0.0
    for val in norm:
        v = float(val)
        alpha = 0.65 if v > prev else 0.35
        prev = prev + alpha * (v - prev)
        clipped = 0.0 if prev < 0.0 else (1.0 if prev > 1.0 else prev)
        out.append(round(clipped, 3))

    return out


def _tokenize_weighted_words(text: str) -> list[list[Any]]:
    """Tokenize narration text into [clean_word, weight] pairs with punctuation pause weights."""
    raw_tokens = text.strip().split()
    if not raw_tokens:
        return []

    entries: list[list[Any]] = []
    for tok in raw_tokens:
        if not any(ch.isalnum() for ch in tok):
            if entries:
                entries[-1][1] += 2.5
            continue

        unquoted = tok.strip(_WRAP_QUOTES)
        if unquoted.endswith((".", "?", "!", "…")):
            pause_w = 4.0
        elif unquoted.endswith((",", ";", ":", "—", "–")):
            pause_w = 2.5
        else:
            pause_w = 0.0

        clean = tok.lstrip(_WRAP_QUOTES).rstrip(_TRAIL_STRIP)
        if not clean:
            clean = tok

        weight = float(max(1, len(clean))) + pause_w
        entries.append([clean, weight])

    return entries


def estimate_word_marks(text: str, speech_duration: float) -> list[WordMark]:
    """Estimate cue-relative word timestamps weighted by character count + punctuation pauses.

    Guarantees words[0].start == 0.0 and words[-1].end == speech_duration for non-empty text.
    """
    entries = _tokenize_weighted_words(text)
    if not entries:
        return []

    duration = max(0.0, float(speech_duration))
    total_w = sum(item[1] for item in entries)
    if total_w <= 0.0:
        total_w = float(len(entries))

    marks: list[WordMark] = []
    cum = 0.0
    last_idx = len(entries) - 1
    for i, (word, w) in enumerate(entries):
        start = 0.0 if i == 0 else duration * (cum / total_w)
        cum += w
        end = duration if i == last_idx else duration * (cum / total_w)
        marks.append(WordMark(word=word, start=start, end=end))

    return marks


def align_word_marks_to_pcm(text: str, pcm: np.ndarray, sr: int) -> list[WordMark]:
    """Align cue-relative word marks to active speech RMS regions in synthesized PCM.

    Weights active speech frames strongly over silent frames so leading/internal pauses
    do not skew word timings. Guarantees monotonic timestamps with ``words[0].start == 0.0``
    and ``words[-1].end == speech_duration`` for non-empty text.
    """
    if sr <= 0:
        raise ValueError(f"sr must be positive, got {sr}")

    entries = _tokenize_weighted_words(text)
    if not entries:
        return []

    arr = np.asarray(pcm, dtype=np.float64)
    if arr.ndim == 2:
        mono = np.mean(arr, axis=1)
    else:
        mono = arr.reshape(-1)

    n_samples = mono.shape[0]
    speech_duration = float(n_samples / sr) if n_samples > 0 else 0.0
    if n_samples == 0 or speech_duration <= 0.0:
        return estimate_word_marks(text, 0.0)

    # Compute fine-grained 10 ms short-time RMS energy curve
    hop = max(1, int(round(0.010 * sr)))
    win = max(hop, int(round(0.020 * sr)))
    n_frames = max(1, int(np.ceil(n_samples / hop)))

    rms = np.zeros(n_frames, dtype=np.float64)
    for i in range(n_frames):
        s = i * hop
        e = min(n_samples, s + win)
        if e > s:
            seg = mono[s:e]
            rms[i] = float(np.sqrt(np.mean(seg * seg)))

    max_rms = float(np.max(rms)) if rms.size else 0.0
    if max_rms <= 1e-6:
        return estimate_word_marks(text, speech_duration)

    active_vals = rms[rms > max_rms * 0.05]
    scale_ref = float(np.percentile(active_vals, 90)) if active_vals.size > 0 else max_rms
    if scale_ref <= 1e-9:
        return estimate_word_marks(text, speech_duration)

    norm_rms = np.clip(rms / scale_ref, 0.0, 1.0)
    # Active speech frames get strong weight; silent frames retain a small positive floor
    # so the cumulative activity curve is strictly monotonic.
    is_active = norm_rms > 0.08
    activity = np.where(is_active, 0.03 + 0.97 * (norm_rms ** 0.6), 0.03)

    cdf = np.concatenate([[0.0], np.cumsum(activity)])
    cdf /= cdf[-1]
    frame_times = np.linspace(0.0, speech_duration, len(cdf), dtype=np.float64)

    # Use character weights (since actual pauses are already encoded in the PCM RMS curve)
    char_weights = [float(max(1, len(word))) for word, _ in entries]
    total_w = sum(char_weights)
    if total_w <= 0.0:
        total_w = float(len(entries))

    marks: list[WordMark] = []
    cum = 0.0
    last_idx = len(entries) - 1
    prev_end = 0.0
    for i, ((word, _), w) in enumerate(zip(entries, char_weights)):
        start = 0.0 if i == 0 else prev_end
        cum += w
        if i == last_idx:
            end = speech_duration
        else:
            frac = min(1.0, max(0.0, cum / total_w))
            end = float(np.interp(frac, cdf, frame_times))
            end = max(start, min(speech_duration, end))
        marks.append(WordMark(word=word, start=start, end=end))
        prev_end = end

    return marks


def find_keyword_match(words: list[WordMark], needle: str) -> float | None:
    """Find cue-relative start time for a keyword needle, or None if unmatched.

    Matching priority:
    1. Exact single-token match or exact multi-word token sequence match.
    2. Case-insensitive substring fallback ONLY when ``len(needle_l) >= 4`` so short
       1-3 char needles (e.g. 'ev', 'in') never falsely match inside unrelated words.
    """
    needle_l = _WHITESPACE_RE.sub(" ", str(needle).strip().lower())
    if not needle_l or not words:
        return None

    low_words = [w.word.lower() for w in words]
    clean_words = [lw.lstrip(_WRAP_QUOTES).rstrip(_TRAIL_STRIP) or lw for lw in low_words]

    if " " not in needle_l:
        for i, (lw, cw) in enumerate(zip(low_words, clean_words)):
            if lw == needle_l or cw == needle_l:
                return float(words[i].start)

        if len(needle_l) >= 4:
            for i, lw in enumerate(low_words):
                if needle_l in lw:
                    return float(words[i].start)
            if len(low_words) >= 2:
                for i in range(len(low_words) - 1):
                    if needle_l in f"{low_words[i]} {low_words[i + 1]}":
                        return float(words[i].start)
        return None

    needle_tokens = needle_l.split()
    n_tokens = len(needle_tokens)
    if len(low_words) >= n_tokens:
        for i in range(len(low_words) - n_tokens + 1):
            if (
                low_words[i : i + n_tokens] == needle_tokens
                or clean_words[i : i + n_tokens] == needle_tokens
            ):
                return float(words[i].start)

    if len(needle_l) >= 4:
        windows = [n_tokens] if n_tokens == 2 else [n_tokens, 2]
        for win in windows:
            if len(low_words) < win:
                continue
            for i in range(len(low_words) - win + 1):
                phrase = " ".join(low_words[i : i + win])
                if needle_l in phrase:
                    return float(words[i].start)

    return None


def resolve_sub_beats(words: list[WordMark], keywords: dict[str, str]) -> dict[str, float]:
    """Resolve keyword labels to cue-relative word start offsets (0.0 fallback if not found).

    Matches exact tokens and multi-word phrases first; falls back to case-insensitive
    substring matching only for needles of length >= 4.
    """
    if not keywords:
        return {}

    resolved: dict[str, float] = {}
    for label, needle in keywords.items():
        found = find_keyword_match(words, str(needle))
        resolved[label] = float(found) if found is not None else 0.0

    return resolved


def _normalize_boundary_marks(
    raw_boundaries: list[dict[str, Any]],
    lead_trim_s: float,
    speech_duration: float,
) -> list[WordMark]:
    """Shift captured Edge TTS WordBoundary marks by lead_trim_s and clamp to [0, speech_duration]."""
    if not raw_boundaries:
        return []

    dur = max(0.0, float(speech_duration))
    marks: list[WordMark] = []
    prev_end = 0.0
    for item in raw_boundaries:
        word = str(item.get("word", "")).strip()
        if not word:
            continue
        raw_s = float(item.get("start", 0.0)) - lead_trim_s
        raw_e = float(item.get("end", raw_s)) - lead_trim_s
        start = max(prev_end, min(dur, max(0.0, raw_s)))
        end = max(start, min(dur, max(0.0, raw_e)))
        marks.append(WordMark(word=word, start=round(start, 6), end=round(end, 6)))
        prev_end = end

    return marks


def _synthesize_edge_tts_raw(
    text: str,
    speed: float,
    voice: str,
) -> tuple[np.ndarray, list[dict[str, Any]]]:
    """Synthesize speech via edge-tts stream(), capturing real WordBoundary timestamps."""
    import edge_tts

    edge_voice = voice if ("Neural" in voice and "*" not in voice and "+" not in voice) else EDGE_DEFAULT_VOICE
    rate_pct = int(round((speed - 1.0) * 100))
    rate_str = f"{rate_pct:+d}%"

    with tempfile.TemporaryDirectory(prefix="v4_edge_tts_") as tmpdir:
        mp3_path = Path(tmpdir) / "cue.mp3"
        wav_path = Path(tmpdir) / "cue.wav"
        raw_boundaries: list[dict[str, Any]] = []

        async def _stream_save() -> None:
            communicate = edge_tts.Communicate(text=text, voice=edge_voice, rate=rate_str)
            with open(mp3_path, "wb") as fh:
                async for chunk in communicate.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        data = chunk.get("data")
                        if data:
                            fh.write(data)
                    elif ctype == "WordBoundary":
                        word_txt = str(chunk.get("text", "")).strip()
                        if word_txt:
                            offset_s = float(chunk.get("offset", 0)) / 10_000_000.0
                            dur_s = float(chunk.get("duration", 0)) / 10_000_000.0
                            raw_boundaries.append(
                                {
                                    "word": word_txt,
                                    "start": offset_s,
                                    "end": offset_s + max(0.0, dur_s),
                                }
                            )

        try:
            asyncio.run(_stream_save())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(_stream_save())
            finally:
                loop.close()

        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-nostats",
            "-i",
            str(mp3_path),
            "-ar",
            str(VOICE_SR),
            "-ac",
            "1",
            "-c:a",
            "pcm_f32le",
            str(wav_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg edge-tts transcode failed ({proc.returncode}): {proc.stderr[-500:]}")

        audio, _ = sf.read(str(wav_path), dtype="float32")
        return np.asarray(audio, dtype=np.float32).reshape(-1), raw_boundaries


def _synthesize_kokoro_raw(text: str, speed: float, voice: str, pipeline: Any = None) -> np.ndarray:
    """Synthesize raw 24 kHz mono float32 PCM using local Kokoro-82M."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    pipe = pipeline if pipeline is not None else _get_kokoro_pipeline()
    resolved_voice = _resolve_kokoro_voice(pipe, voice)

    def _collect() -> list[np.ndarray]:
        parts: list[np.ndarray] = []
        for _, _, chunk in pipe(text, voice=resolved_voice, speed=speed):
            if chunk is None:
                continue
            if hasattr(chunk, "detach"):
                arr = chunk.detach().cpu().numpy()
            else:
                arr = np.asarray(chunk)
            parts.append(np.asarray(arr, dtype=np.float32).reshape(-1))
        return parts

    if pipeline is None:
        import torch

        with torch.inference_mode():
            chunks = _collect()
    else:
        chunks = _collect()

    if not chunks:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(chunks)


def _cue_cache_paths(
    text: str,
    style: str,
    cache_dir: Path,
    voice: str,
    provider: str,
) -> tuple[Path, Path]:
    """Return deterministic (wav_path, words_json_path) for a cue cache entry."""
    speed, gain_db = STYLE_PROFILES[style]
    key_material = f"{provider}|{voice}|{speed:.4f}|{gain_db:.2f}|{text}"
    digest = hashlib.sha256(key_material.encode("utf-8")).hexdigest()[:18]
    wav_path = Path(cache_dir) / f"{digest}.wav"
    words_path = Path(cache_dir) / f"{digest}.words.json"
    return wav_path, words_path


def _load_cached_word_marks(words_path: Path, speech_duration: float) -> list[WordMark] | None:
    """Load sidecar .words.json if present and valid."""
    if not words_path.is_file():
        return None
    try:
        payload = json.loads(words_path.read_text(encoding="utf-8"))
        if not isinstance(payload, list) or not payload:
            return None
        dur = max(0.0, float(speech_duration))
        marks: list[WordMark] = []
        prev_end = 0.0
        for row in payload:
            word = str(row["word"])
            start = max(prev_end, min(dur, max(0.0, float(row["start"]))))
            end = max(start, min(dur, max(0.0, float(row["end"]))))
            marks.append(WordMark(word=word, start=start, end=end))
            prev_end = end
        return marks if marks else None
    except Exception:
        return None


def synthesize_single_cue(
    text: str,
    style: str,
    cache_dir: Path,
    voice: str = DEFAULT_VOICE,
    provider: str = "kokoro",
    pipeline: Any = None,
) -> tuple[np.ndarray, int]:
    """Synthesize (or load cached) 24 kHz mono WAV for a single narration cue.

    Caches under cache_dir / f"{sha256[:18]}.wav" keyed by provider|voice|speed|gain|text.
    When provider == 'edge', also caches captured WordBoundary marks in a sidecar .words.json.
    Never applies global atempo warping.
    """
    if style not in STYLE_PROFILES:
        raise ValueError(f"Unknown cue style {style!r}; expected one of {tuple(STYLE_PROFILES)}")

    text = normalize_spoken_punctuation(text)
    speed, gain_db = STYLE_PROFILES[style]
    cache_dir = Path(cache_dir)
    cache_path, words_path = _cue_cache_paths(text, style, cache_dir, voice, provider)

    if cache_path.exists():
        audio, sr = sf.read(str(cache_path), dtype="float32")
        mono = np.asarray(audio, dtype=np.float32)
        if mono.ndim == 2:
            mono = np.mean(mono, axis=1).astype(np.float32)
        return mono.reshape(-1), int(sr)

    raw_boundaries: list[dict[str, Any]] | None = None
    if provider == "kokoro":
        raw = _synthesize_kokoro_raw(text=text, speed=speed, voice=voice, pipeline=pipeline)
    elif provider == "edge":
        raw, raw_boundaries = _synthesize_edge_tts_raw(text=text, speed=speed, voice=voice)
    else:
        raise ValueError(f"Unsupported voice provider: {provider!r}")

    gain_linear = float(10.0 ** (gain_db / 20.0))
    scaled = np.clip(raw.astype(np.float32, copy=False) * gain_linear, -0.99, 0.99)
    trimmed, lead_trim_samples = _trim_silence_with_offset(scaled)

    cache_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = cache_path.with_suffix(".tmp.wav")
    sf.write(str(tmp_path), trimmed, VOICE_SR, subtype="FLOAT")
    tmp_path.replace(cache_path)

    if provider == "edge" and raw_boundaries:
        speech_dur = float(trimmed.shape[0] / VOICE_SR)
        lead_trim_s = float(lead_trim_samples / VOICE_SR)
        normalized = _normalize_boundary_marks(raw_boundaries, lead_trim_s, speech_dur)
        if normalized:
            tmp_words = words_path.with_suffix(".tmp.json")
            tmp_words.write_text(
                json.dumps(
                    [{"word": m.word, "start": m.start, "end": m.end} for m in normalized],
                    indent=2,
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            tmp_words.replace(words_path)

    return trimmed, VOICE_SR


def synthesize_cues(
    cues: list[CueSpec],
    cache_dir: Path,
    out_voice_wav: Path,
    voice: str = DEFAULT_VOICE,
    provider: str = "kokoro",
    fps: int = 60,
    pipeline: Any = None,
) -> tuple[list[TimelineCue], list[float], list[dict[str, Any]], list[tuple[float, float]], float]:
    """Synthesize and assemble all episode cues with natural inter-cue pauses (no global atempo).

    Timing conventions:
    - ``TimelineCue.start``, ``speech_end``, and ``end`` are in **absolute timeline seconds**.
    - ``TimelineCue.words`` and ``TimelineCue.sub_beats`` are in **cue-relative seconds**
      spanning ``[0.0 .. speech_end - start]``.
    - ``sfx_events`` entries ``{"kind", "time", "gain_db"}`` are in **absolute timeline seconds**,
      resolving trigger anchors as:
      * ``None`` or ``"start"`` -> ``cue.start + offset``
      * ``"speech_end"`` -> ``cue.speech_end + offset``
      * ``"end"`` -> ``cue.end + offset``
      * ``<sub_beat_key>`` -> ``cue.start + sub_beats[anchor] + offset``
    - ``pause_windows`` contains ``(cue.speech_end, cue.end)`` for every cue with
      ``pause_duration >= 1.5`` seconds.

    Returns:
        ``(timeline_cues, lip_sync, sfx_events, pause_windows, total_duration)``
    """
    cache_dir = Path(cache_dir)
    out_voice_wav = Path(out_voice_wav)
    out_voice_wav.parent.mkdir(parents=True, exist_ok=True)

    timeline_cues: list[TimelineCue] = []
    sfx_events: list[dict[str, Any]] = []
    pcm_parts: list[np.ndarray] = []
    cursor_samples = 0

    for cue in cues:
        pcm, sr = synthesize_single_cue(
            text=cue.text,
            style=cue.style,
            cache_dir=cache_dir,
            voice=voice,
            provider=provider,
            pipeline=pipeline,
        )
        if sr != VOICE_SR:
            raise ValueError(f"Expected {VOICE_SR} Hz audio from synthesizer, got {sr} Hz")

        pcm_1d = np.asarray(pcm, dtype=np.float32).reshape(-1)
        speech_samples = int(pcm_1d.shape[0])
        pause_samples = max(0, int(round(max(0.0, float(cue.pause_after)) * sr)))

        start_s = cursor_samples / sr
        speech_end_s = (cursor_samples + speech_samples) / sr
        end_s = (cursor_samples + speech_samples + pause_samples) / sr
        speech_dur = speech_samples / sr
        pause_dur = pause_samples / sr

        words: list[WordMark] | None = None
        if provider == "edge" and cue.style in STYLE_PROFILES:
            _, words_path = _cue_cache_paths(
                normalize_spoken_punctuation(cue.text),
                cue.style,
                cache_dir,
                voice,
                provider,
            )
            words = _load_cached_word_marks(words_path, speech_dur)
        if words is None:
            words = align_word_marks_to_pcm(cue.text, pcm_1d, sr)

        sub_beats = resolve_sub_beats(words, cue.keywords)

        tc = TimelineCue(
            id=cue.id,
            scene=cue.scene,
            text=cue.text,
            style=cue.style,
            start=round(start_s, 6),
            speech_end=round(speech_end_s, 6),
            end=round(end_s, 6),
            pause_duration=round(pause_dur, 6),
            words=words,
            sub_beats=sub_beats,
            sfx=list(cue.sfx),
            stage_state=dict(cue.stage_state),
            subtitle=cue.subtitle,
        )
        timeline_cues.append(tc)

        for trig in cue.sfx:
            anchor = trig.anchor
            if anchor is None or anchor == "start":
                base_t = tc.start
            elif anchor == "speech_end":
                base_t = tc.speech_end
            elif anchor == "end":
                base_t = tc.end
            elif anchor in sub_beats:
                base_t = tc.start + sub_beats[anchor]
            else:
                base_t = tc.start

            event_t = max(0.0, round(base_t + float(trig.offset), 6))
            sfx_events.append(
                {
                    "kind": trig.kind,
                    "time": event_t,
                    "gain_db": float(trig.gain_db),
                }
            )

        if speech_samples > 0:
            pcm_parts.append(pcm_1d)
        if pause_samples > 0:
            pcm_parts.append(np.zeros(pause_samples, dtype=np.float32))

        cursor_samples += speech_samples + pause_samples

    sfx_events.sort(key=lambda ev: ev["time"])
    pause_windows: list[tuple[float, float]] = [
        (tc.speech_end, tc.end) for tc in timeline_cues if tc.pause_duration >= 1.5
    ]

    full_pcm = np.concatenate(pcm_parts) if pcm_parts else np.zeros(0, dtype=np.float32)
    total_duration = float(full_pcm.shape[0] / VOICE_SR)

    sf.write(str(out_voice_wav), full_pcm, VOICE_SR, subtype="FLOAT")
    lip_sync = compute_lip_sync_envelope(full_pcm, sr=VOICE_SR, fps=fps)

    return timeline_cues, lip_sync, sfx_events, pause_windows, total_duration
