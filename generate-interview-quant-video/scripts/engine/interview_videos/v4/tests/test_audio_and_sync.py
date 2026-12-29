"""Audio engine and word-sync tests for interview_videos.v4."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from interview_videos.v4.audio_mix import mix_episode_audio, probe_audio_metrics
from interview_videos.v4.schema import CueSpec, SfxTrigger
from interview_videos.v4.sfx import (
    SFX_KINDS,
    SR,
    build_sfx_track,
    synthesize_ambient_bed,
    synthesize_sfx,
)
from interview_videos.v4 import voice as voice_mod
from interview_videos.v4.voice import (
    DEFAULT_VOICE,
    STYLE_PROFILES,
    VOICE_SR,
    align_word_marks_to_pcm,
    normalize_spoken_punctuation,
    synthesize_cues,
    synthesize_single_cue,
)


def test_all_9_sfx_kinds_synthesize_finite_bounded_deterministic_float32():
    assert SR == 48000
    assert SFX_KINDS == (
        "pop",
        "whoosh",
        "tick",
        "chime",
        "thud",
        "click",
        "stamp",
        "draw",
        "riser",
    )
    assert len(SFX_KINDS) == 9
    for kind in SFX_KINDS:
        wave = synthesize_sfx(kind, sr=SR)
        repeat = synthesize_sfx(kind, sr=SR)
        assert wave.ndim == 1 and wave.size > 200
        assert wave.dtype == np.float32
        assert np.all(np.isfinite(wave))
        peak = float(np.max(np.abs(wave)))
        assert 0.05 < peak <= 1.0
        assert np.array_equal(wave, repeat)

    with pytest.raises(ValueError):
        synthesize_sfx("unknown_fx", sr=SR)


def test_ambient_bed_stereo_finite_and_distinct_per_track():
    beds: dict[str, np.ndarray] = {}
    for track in ("finance", "quant", "coding"):
        bed = synthesize_ambient_bed(6.0, sr=SR, track=track)
        assert bed.shape == (6 * SR, 2)
        assert bed.dtype == np.float32
        assert np.all(np.isfinite(bed))
        peak = float(np.max(np.abs(bed)))
        assert 0.05 < peak <= 0.6
        assert peak <= 0.55
        # Smooth edge fade-in and fade-out
        assert float(np.max(np.abs(bed[:20]))) < 0.01
        assert float(np.max(np.abs(bed[-20:]))) < 0.01
        beds[track] = bed

    # Distinct tracks should produce distinct waveforms
    assert not np.allclose(beds["finance"], beds["quant"])
    assert not np.allclose(beds["quant"], beds["coding"])
    assert not np.allclose(beds["finance"], beds["coding"])


def test_align_word_marks_to_pcm_monotonic_and_pause_aware():
    sr = VOICE_SR
    # Speech burst 1 (0.4s..1.0s), internal pause (1.0s..2.0s), speech burst 2 (2.0s..2.6s)
    t_burst = np.linspace(0.0, 0.6, int(0.6 * sr), endpoint=False)
    burst = (0.35 * np.sin(2.0 * np.pi * 220.0 * t_burst)).astype(np.float32)
    pcm = np.concatenate(
        [
            np.zeros(int(0.4 * sr), dtype=np.float32),
            burst,
            np.zeros(int(1.0 * sr), dtype=np.float32),
            burst,
        ]
    )
    speech_dur = len(pcm) / sr
    text = "First clause here. Second clause now."
    marks = align_word_marks_to_pcm(text, pcm, sr)

    assert len(marks) == 6
    assert marks[0].start == 0.0
    assert abs(marks[-1].end - speech_dur) < 1e-6
    for i, wm in enumerate(marks):
        assert wm.start < wm.end
        if i > 0:
            assert wm.start >= marks[i - 1].end - 1e-9

    # Because of the 1.0s internal silence between 1.0s and 2.0s,
    # the first half ends before 1.5s and the second half starts after 1.5s
    assert marks[2].end < 1.9
    assert marks[3].start > 1.0


def test_edge_word_boundary_sidecar_caching_and_loading(tmp_path: Path, monkeypatch):
    sr = VOICE_SR
    dur = 1.6
    t = np.linspace(0.0, dur, int(dur * sr), endpoint=False)
    raw_pcm = (0.25 * np.sin(2.0 * np.pi * 200.0 * t)).astype(np.float32)
    raw_boundaries = [
        {"word": "Three", "start": 0.05, "end": 0.40},
        {"word": "cards", "start": 0.45, "end": 0.90},
        {"word": "now", "start": 1.00, "end": 1.50},
    ]

    def fake_edge_raw(text: str, speed: float, voice: str):
        return raw_pcm, raw_boundaries

    monkeypatch.setattr(voice_mod, "_synthesize_edge_tts_raw", fake_edge_raw)

    cache_dir = tmp_path / "cache"
    pcm, out_sr = synthesize_single_cue(
        "Three cards now",
        "explain",
        cache_dir=cache_dir,
        voice="en-US-AndrewMultilingualNeural",
        provider="edge",
    )
    assert out_sr == sr
    assert pcm.size > 0

    word_files = list(cache_dir.glob("*.words.json"))
    assert len(word_files) == 1
    cached_json = json.loads(word_files[0].read_text(encoding="utf-8"))
    assert [w["word"] for w in cached_json] == ["Three", "cards", "now"]

    cues = [
        CueSpec(
            id="hook",
            scene="hook",
            text="Three cards now",
            style="explain",
            pause_after=0.2,
            keywords={"cards": "cards"},
            sfx=[SfxTrigger(kind="stamp", offset=0.0, anchor="cards")],
        )
    ]
    timeline_cues, lip_sync, sfx_events, pause_windows, total_dur = synthesize_cues(
        cues=cues,
        cache_dir=cache_dir,
        out_voice_wav=tmp_path / "voice.wav",
        voice="en-US-AndrewMultilingualNeural",
        provider="edge",
        fps=60,
    )
    assert len(timeline_cues) == 1
    assert [w.word for w in timeline_cues[0].words] == ["Three", "cards", "now"]
    assert abs(timeline_cues[0].sub_beats["cards"] - 0.45) < 0.05
    assert sfx_events[0]["kind"] == "stamp"
    assert total_dur > 1.5
    assert len(lip_sync) == round(total_dur * 60)
    assert pause_windows == []


def test_mix_episode_audio_masters_to_minus_16_lufs_and_safe_peak(tmp_path: Path):
    sr_v = VOICE_SR
    dur = 8.0
    t = np.linspace(0.0, dur, int(dur * sr_v), endpoint=False)
    # Realistic modulated speech-like signal so loudnorm settles tightly near -16 LUFS
    env = 0.65 + 0.35 * np.sin(2.0 * np.pi * 2.5 * t)
    voice = (0.22 * env * (np.sin(2.0 * np.pi * 175.0 * t) + 0.4 * np.sin(2.0 * np.pi * 350.0 * t))).astype(
        np.float32
    )
    voice[int(3.0 * sr_v) : int(4.8 * sr_v)] = 0.0  # 1.8s pause window
    voice_path = tmp_path / "voice.wav"
    sf.write(str(voice_path), voice, sr_v)

    sfx_events = [
        {"kind": "riser", "time": 2.6, "gain_db": -10.0},
        {"kind": "stamp", "time": 4.8, "gain_db": -8.0},
        {"kind": "draw", "time": 5.5, "gain_db": -10.0},
    ]
    out_wav = tmp_path / "master.wav"
    metrics = mix_episode_audio(
        voice_wav=voice_path,
        duration_s=dur,
        sfx_events=sfx_events,
        pause_windows=[(3.0, 4.8)],
        track="finance",
        out_wav=out_wav,
    )
    assert out_wav.exists()
    data, sr = sf.read(str(out_wav))
    assert sr == SR and data.shape == (int(dur * SR), 2)
    assert np.all(np.isfinite(data))

    probed = probe_audio_metrics(out_wav)
    assert -17.0 <= probed["integrated_lufs"] <= -15.0
    assert probed["max_peak_db"] <= -1.0
    assert metrics["max_peak_db"] <= -1.0
    assert abs(probed["duration_s"] - dur) < 0.05


def test_outro_style_profile_and_normalize_spoken_punctuation():
    assert STYLE_PROFILES["outro"] == (1.05, 1.0)
    assert STYLE_PROFILES["outro"][0] == 1.05

    # Replaces em-dash, en-dash, double-hyphen, and spaced/standalone hyphens
    assert normalize_spoken_punctuation("Wait — what happens next?") == "Wait, what happens next?"
    assert normalize_spoken_punctuation("Zero–sum game") == "Zero, sum game"
    assert normalize_spoken_punctuation("Fast -- reliable -- clean") == "Fast, reliable, clean"
    assert normalize_spoken_punctuation("Alpha - beta - gamma") == "Alpha, beta, gamma"
    assert normalize_spoken_punctuation("- Leading dash") == "Leading dash"
    assert normalize_spoken_punctuation("Trailing dash -") == "Trailing dash"
    assert normalize_spoken_punctuation("Done, -- now.") == "Done, now."

    # Preserves single hyphens inside compound words
    compound = "A risk-free, one-year trade-off with downside-only risk."
    assert normalize_spoken_punctuation(compound) == compound

    # Mixed sentence: dashes replaced, compounds preserved
    mixed = "This risk-free trade-off — unlike a one-year bond -- stays downside-only - always."
    normalized = normalize_spoken_punctuation(mixed)
    for banned in ("—", "–", "--", " - "):
        assert banned not in normalized
    for kept in ("risk-free", "trade-off", "one-year", "downside-only"):
        assert kept in normalized
