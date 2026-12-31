import math
import struct
import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from tools.audio_energy import audio_peaks, detect_audio_silences
from tools.candidates import deduplicate_candidates, merge_candidates, rerank_prefilled_candidates
from tools.edit import export_vertical, probe_export
from tools.hook_card import render_hook_card
from tools.judge import detect_interruptions, suggest_tight_segments
from tools.layout import detect_facecam_timeline, detect_zoom_facecam_box
from tools.scan import write_transcript_map


def _write_pcm_wav(path: Path, samples: np.ndarray, rate: int = 16000) -> Path:
    clipped = np.clip(samples, -32767, 32767).astype(np.int16)
    with wave.open(str(path), "w") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(rate)
        fh.writeframes(clipped.tobytes())
    return path


def _frame_array(video: Path, tmp_path: Path, name: str, at_s: float) -> np.ndarray:
    jpg = tmp_path / name
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-v", "error", "-ss", str(at_s), "-i", str(video),
            "-frames:v", "1", str(jpg),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return np.asarray(Image.open(jpg).convert("RGB"))


def test_export_vertical_rejects_unoffset_source_caption_timestamps(tmp_path):
    """Prevents Clip-2-style silent captionless exports when raw source timestamps are passed."""
    src = tmp_path / "short.mp4"
    dest = tmp_path / "out.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=black:s=1280x720:d=3:r=30",
            "-f", "lavfi", "-i", "sine=f=440:d=3",
            "-shortest", str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    bad_captions = [{"start": 2607.5, "end": 2610.0, "text": "STOP THAT"}]
    with pytest.raises(ValueError, match="exceeds clip duration"):
        export_vertical(src, dest, "gameplay_crop", "", bad_captions)


def test_hook_card_uses_per_line_tight_pills_not_giant_rectangle(tmp_path):
    """Shorter lines must have transparent margins outside their own tight pill."""
    out = tmp_path / "per_line.png"
    path, w, h = render_hook_card(
        "xQc started vibe coding with two PCs and is already losing it 😭",
        out,
    )
    img = Image.open(path).convert("RGBA")
    # If line 3 is noticeably narrower than the widest line, the outer bottom-left corner stays transparent
    # Check at least one line corner or check that outer margin is transparent (no giant drop-shadow box)
    assert img.getpixel((0, 0))[3] == 0
    assert img.getpixel((w - 1, h - 1))[3] == 0
    # Verify bigger font produces taller card than old 44px single-line height
    assert h >= 140


def test_global_audio_calibration_stops_post_silence_false_positives(tmp_path):
    """On a >=60s audio track, resuming normal speech after a 2s silence must NOT trigger a peak."""
    rate = 16000
    dur = 70
    t = np.arange(rate * dur, dtype=np.float32) / rate
    # Normal talking at amp=2200, with 2.5s silences every 10s, plus ONE genuine loud shout at t=45s (amp=22000)
    wave_sig = 2200.0 * np.sin(2 * math.pi * 800.0 * t)
    for pause_t in (10, 20, 30, 55):
        wave_sig[int(pause_t * rate) : int((pause_t + 2.5) * rate)] = 0.0
    wave_sig[int(45.0 * rate) : int(45.5 * rate)] = 22000.0 * np.sin(
        2 * math.pi * 800.0 * t[int(45.0 * rate) : int(45.5 * rate)]
    )
    wav = _write_pcm_wav(tmp_path / "long_speech.wav", wave_sig, rate=rate)
    peaks = audio_peaks(wav)
    assert any(abs(p["t"] - 45.0) < 0.8 for p in peaks)
    # Must NOT fire false positives right after the 10s, 20s, 30s, 55s silences
    for resume_t in (12.5, 22.5, 32.5, 57.5):
        assert not any(abs(p["t"] - resume_t) < 0.6 for p in peaks)


def test_detect_audio_silences_finds_true_dead_air(tmp_path):
    rate = 16000
    dur = 12
    t = np.arange(rate * dur, dtype=np.float32) / rate
    sig = 3000.0 * np.sin(2 * math.pi * 600.0 * t)
    sig[int(4.0 * rate) : int(7.2 * rate)] = 0.0
    wav = _write_pcm_wav(tmp_path / "sil.wav", sig, rate=rate)
    spans = detect_audio_silences(wav, min_silence_s=1.8)
    assert len(spans) == 1
    assert 3.8 <= spans[0]["start"] <= 4.3
    assert 6.9 <= spans[0]["end"] <= 7.4


def test_candidate_nms_and_editorial_rerank():
    signals = [
        {"t": 100.0, "kind": "audio"},
        {"t": 101.0, "kind": "transcript"},
        {"t": 102.0, "kind": "audio"},
        {"t": 103.0, "kind": "transcript"},
        # Nearby weaker duplicate 14s later -> should be suppressed by NMS
        {"t": 115.0, "kind": "audio"},
        {"t": 116.0, "kind": "frames"},
    ]
    merged = merge_candidates(signals, duration_s=400.0)
    assert len(merged) == 1
    assert merged[0]["score"] > 4.0  # continuous density bonus applied

    # Reranking penalizes massive dead-air windows so clean clips jump to #1
    prefilled = [
        {"peak": 100.0, "score": 5.0, "signals": ["audio", "transcript"], "speech_gap_s": 24.0, "opening_hook": {"hook_delta": 0.0}, "muted": False},
        {"peak": 300.0, "score": 4.0, "signals": ["audio", "transcript"], "speech_gap_s": 2.0, "opening_hook": {"hook_delta": 0.4}, "muted": False},
    ]
    ranked = rerank_prefilled_candidates(prefilled)
    assert ranked[0]["peak"] == 300.0
    assert ranked[0]["editorial_score"] == 4.4
    assert ranked[1]["editorial_score"] == 3.5


def test_general_purpose_silence_excision_suggest_tight_segments():
    transcript = {
        "segments": [
            {"start": 10.0, "end": 18.0, "text": "Okay watch this crazy bug right now."},
            # 3.5s dead silence from 18.0 to 21.5
            {"start": 21.5, "end": 30.0, "text": "Wait no way it actually crashed!"},
        ]
    }
    ints = detect_interruptions(transcript, 10.0, 30.0)
    assert any(item["kind"] == "dead_gap" for item in ints)
    tight = suggest_tight_segments(10.0, 30.0, ints, max_gap_s=2.5, pad_s=0.15)
    assert len(tight) == 2
    assert tight[0] == [10.0, 18.15]
    assert tight[1] == [21.35, 30.0]


def test_write_transcript_map_generates_compact_beat_summary(tmp_path):
    transcript = {
        "segments": [
            {"start": 2.0, "end": 10.0, "text": "Opening beat setup."},
            {"start": 65.0, "end": 75.0, "text": "Second minute big payoff!"},
        ]
    }
    signals = [{"t": 68.0, "kind": "audio"}, {"t": 70.0, "kind": "chat"}]
    out = write_transcript_map(tmp_path, transcript, signals, beat_s=60.0)
    body = out.read_text(encoding="utf-8")
    assert "[00:00-01:00]" in body
    assert "[01:00-01:15]" in body
    assert "[AUDIO,CHAT]" in body


def test_dynamic_zoom_gameplay_stack_keeps_face_out_of_bottom_panel(tmp_path):
    """When source video zooms 2x into top-left facecam mid-clip, top tracks zoomed face and bottom excludes it."""
    src = tmp_path / "zoom_src.mp4"
    dest = tmp_path / "zoom_out.mp4"
    # 0..2s: normal top-left bright-green facecam (320x240) on dark-blue screen (1280x720)
    # 2..4s: 2x punch-in zoom! Facecam expands to bright-green 640x480 at (0,0) on dark-blue screen
    subprocess.check_call(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0x1020A0:s=1280x720:d=4:r=30",
            "-f", "lavfi", "-i", "color=c=0x00E040:s=320x240:d=2:r=30",
            "-f", "lavfi", "-i", "color=c=0x00E040:s=640x480:d=2:r=30",
            "-f", "lavfi", "-i", "sine=f=440:d=4",
            "-filter_complex",
            "[0:v][1:v]overlay=0:0:enable='between(t,0,2)'[s1];"
            "[s1][2:v]overlay=0:0:enable='between(t,2,4)'[outv]",
            "-map", "[outv]", "-map", "3:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_facecam = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.333}
    timeline = detect_facecam_timeline(src, base_facecam, sample_fps=2.0, min_segment_s=0.8)
    assert len(timeline) >= 2
    assert any(seg["is_zoom"] for seg in timeline)

    export_vertical(
        src,
        dest,
        "gameplay_stack",
        "",
        [],
        facecam=base_facecam,
        keep_chat=True,
    )
    info = probe_export(dest)
    assert info["width"] == 1080
    assert info["height"] == 1920

    # Check both unzoomed (t=1.0s) and zoomed (t=3.0s) frames:
    # Top panel (y=100..650) must be green (facecam), bottom panel (y=850..1800) must be blue (ZERO green bleed!)
    for label, at_s in (("normal", 1.0), ("zoomed", 3.0)):
        arr = _frame_array(dest, tmp_path, f"check_{label}.jpg", at_s)
        top = arr[100:650, 100:980]
        bot = arr[850:1800, 100:980]
        # Top should be predominantly green (G > B + 60)
        assert float(top[:, :, 1].mean()) > float(top[:, :, 2].mean()) + 60.0, f"{label} top panel lost facecam"
        # Bottom should be predominantly blue (B > G + 60) with near-zero green facecam bleed
        green_in_bot = np.mean((bot[:, :, 1].astype(int) - bot[:, :, 2].astype(int)) > 40)
        assert green_in_bot < 0.02, f"{label} bottom panel had {green_in_bot:.1%} facecam bleed!"


def test_dynamic_zoom_handles_full_clip_uniform_zoom(tmp_path):
    """When the entire clip is zoomed compared to base_overlay, bottom still excludes zoomed facecam."""
    src = tmp_path / "full_zoom.mp4"
    dest = tmp_path / "full_zoom_out.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0x1020A0:s=1280x720:d=2:r=30",
            "-f", "lavfi", "-i", "color=c=0x00E040:s=640x480:d=2:r=30",
            "-f", "lavfi", "-i", "sine=f=440:d=2",
            "-filter_complex", "[0:v][1:v]overlay=0:0[outv]",
            "-map", "[outv]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_facecam = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.333}
    export_vertical(src, dest, "gameplay_stack", "", [], facecam=base_facecam, keep_chat=True)
    arr = _frame_array(dest, tmp_path, "full_zoom_check.jpg", 1.0)
    bot = arr[850:1800, 100:980]
    green_in_bot = np.mean((bot[:, :, 1].astype(int) - bot[:, :, 2].astype(int)) > 40)
    assert green_in_bot < 0.02


def test_prefill_window_uses_audio_silence_spans_and_rerank_penalizes_choppy_windows():
    from tools.judge import prefill_window

    transcript = {
        "segments": [
            {"start": 0.0, "end": 12.0, "text": "Wait watch this crazy bug right now."},
            {"start": 12.0, "end": 30.0, "text": "Still talking cleanly with no gaps."},
        ]
    }
    silences = [{"start": 14.0, "end": 18.0, "duration": 4.0}]
    row = prefill_window(
        {"start": 0.0, "end": 30.0, "peak": 15.0, "signals": ["audio", "transcript"], "score": 4.0},
        transcript,
        silence_spans=silences,
    )
    assert len(row["tight_segments"]) == 2
    assert row["tight_segments"][0] == [0.0, 14.15]
    assert row["tight_segments"][1] == [17.85, 30.0]

    # Fragmented multi-gap window must rank below clean continuous window with same base score
    choppy = {
        "start": 0.0, "end": 75.0, "peak": 50.0, "score": 4.5,
        "signals": ["audio", "transcript"], "speech_gap_s": 5.0,
        "opening_hook": {"hook_delta": 0.0}, "muted": False,
        "tight_segments": [[0, 8], [13, 21], [26, 35], [40, 48], [53, 62], [67, 75]],
    }
    clean = {
        "start": 100.0, "end": 175.0, "peak": 130.0, "score": 4.5,
        "signals": ["audio", "transcript"], "speech_gap_s": 2.0,
        "opening_hook": {"hook_delta": 0.0}, "muted": False,
        "tight_segments": [[100.0, 175.0]],
    }
    ranked = rerank_prefilled_candidates([choppy, clean])
    assert ranked[0]["peak"] == 130.0
    assert ranked[0]["editorial_score"] > ranked[1]["editorial_score"]


def test_validate_segment_coherence_flags_franken_stitches_and_allows_micro_cuts():
    from tools.judge import validate_segment_coherence

    # xQc Clip 2 pattern: 42.2s macro-jump even though Part 2 is already 32.8s standalone!
    warns = validate_segment_coherence([(2132.0, 2145.2), (2187.4, 2220.2)])
    assert len(warns) == 1
    assert "42.2s" in warns[0]
    assert "standalone" in warns[0].lower()

    # Tight 3.0s micro-cut inside one beat -> zero warnings
    assert validate_segment_coherence([(10.0, 25.0), (28.0, 45.0)]) == []

    # Single continuous segment -> zero warnings
    assert validate_segment_coherence([(2187.4, 2220.2)]) == []

    # Gap > 25s even when neither half is >= 28s -> warning
    long_gap = validate_segment_coherence([(10.0, 20.0), (50.0, 62.0)])
    assert len(long_gap) == 1
    assert "30.0s" in long_gap[0]


def test_choose_layout_and_yunet_model_and_no_silent_downgrade(tmp_path, capsys):
    from tools.edit import _prepare_layout_filter
    from tools.layout import YUNET_MODEL_PATH, _get_yunet_detector, choose_layout, compute_bottom_crop

    # Coding/AI/react/"edited" screen with corner facecam must use gameplay_stack
    assert choose_layout("edited", True) == "gameplay_stack"
    assert choose_layout("edited", False) == "edited_fill"
    assert choose_layout("irl", True) == "irl_fill"
    assert choose_layout("just_chatting", True) == "chat_face"

    # Bundled YuNet ONNX model exists and loads
    assert YUNET_MODEL_PATH.exists()
    assert _get_yunet_detector() is not None

    # Bottom crop cleanly excludes top-left webcam + chat column beneath it
    gx, gy, gw, gh = compute_bottom_crop(1920, 1080, {"x": 0.0, "y": 0.0, "w": 0.24, "h": 0.25})
    assert gx >= int(1920 * 0.24) - 2
    assert gw <= 1920 - gx

    # Plain solid video with NO facecam anywhere must emit explicit stderr warning on downgrade
    blank = tmp_path / "blank.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x101820:s=640x360:d=1:r=15",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(blank),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    resolved_layout, _ = _prepare_layout_filter(blank, "gameplay_stack", facecam=None)
    assert resolved_layout == "gameplay_crop"
    captured_err = capsys.readouterr().err
    assert "downgrading gameplay_stack -> gameplay_crop" in captured_err

    # Bottom-corner facecam snaps symmetrically to bottom edge
    from tools.layout import expand_overlay_box
    br_box = expand_overlay_box({"x": 0.82, "y": 0.72, "w": 0.09, "h": 0.10}, min_w=0.14, min_h=0.14)
    assert abs((br_box["x"] + br_box["w"]) - 1.0) < 1e-6
    assert abs((br_box["y"] + br_box["h"]) - 1.0) < 1e-6


def test_mixed_mode_split_fullscreen_split_and_audit(tmp_path):
    """Mixed split_stack -> fullscreen_face -> split_stack draws divider ONLY on split_stack and passes audit."""
    from tools.layout import audit_clip_framing

    src = tmp_path / "mixed_src.mp4"
    dest = tmp_path / "mixed_out.mp4"
    # 0..1s: green TL cam on bright-blue screen; 1..2s: bright-orange fullscreen cam; 2..3s: green TL cam on bright-blue screen
    subprocess.check_call(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0x2060D0:s=1280x720:d=3:r=30",
            "-f", "lavfi", "-i", "color=c=0x20D050:s=320x240:d=3:r=30",
            "-f", "lavfi", "-i", "color=c=0xE08020:s=1280x720:d=1:r=30",
            "-f", "lavfi", "-i", "sine=f=440:d=3",
            "-filter_complex",
            "[0:v][1:v]overlay=0:0:enable='lt(t,1)+gt(t,2)'[s1];"
            "[s1][2:v]overlay=0:0:enable='between(t,1,2)'[outv]",
            "-map", "[outv]", "-map", "3:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ov = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.333}
    clip_layout = {
        "has_facecam": True,
        "base_overlay": ov,
        "quadrant": "TL",
        "has_border": True,
        "segments": [
            {"start": 0.0, "end": 1.0, "mode": "split_stack", "state": "corner_cam", "overlay": ov, "is_zoom": False, "face_box": None, "face_center": None, "chat_box": None, "bottom_crop": None, "frames": []},
            {"start": 1.0, "end": 2.0, "mode": "fullscreen_face", "state": "fullscreen_cam", "overlay": None, "is_zoom": False, "face_box": {"x": 0.35, "y": 0.20, "w": 0.30, "h": 0.45}, "face_center": (0.5, 0.45), "chat_box": None, "bottom_crop": None, "frames": []},
            {"start": 2.0, "end": 3.0, "mode": "split_stack", "state": "corner_cam", "overlay": ov, "is_zoom": False, "face_box": None, "face_center": None, "chat_box": None, "bottom_crop": None, "frames": []},
        ],
    }
    export_vertical(src, dest, "gameplay_stack", "", [], facecam=ov, keep_chat=True, clip_layout=clip_layout)

    # Split segment (t=0.5s) MUST have black seam at y=765..771
    arr_split = _frame_array(dest, tmp_path, "mix_split.jpg", 0.5)
    assert float(arr_split[765:771, 100:980].mean()) < 15.0

    # Fullscreen segment (t=1.5s) MUST NOT have black seam bar (must be orange across y=765..771)
    arr_full = _frame_array(dest, tmp_path, "mix_full.jpg", 1.5)
    assert float(arr_full[765:771, 100:980].mean()) > 60.0

    # audit_clip_framing passes on clean mixed-mode clip (zero fullscreen_seam_count)
    audit = audit_clip_framing(dest, clip_layout=clip_layout, samples=6)
    assert audit["metrics"]["fullscreen_seam_count"] == 0

    # audit_clip_framing FAILS if a black divider bar is mistakenly drawn on a fullscreen video
    bad_full = tmp_path / "bad_full.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0xE08020:s=1080x1920:d=1:r=15",
            "-vf", "drawbox=x=0:y=764:w=1080:h=8:color=black:t=fill",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(bad_full),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    bad_layout = {"has_facecam": False, "base_overlay": None, "segments": [{"start": 0.0, "end": 1.0, "mode": "fullscreen_face"}]}
    bad_audit = audit_clip_framing(bad_full, clip_layout=bad_layout, samples=3)
    assert not bad_audit["ok"]
    assert any("black divider bar" in w for w in bad_audit["warnings"])


def test_video_and_cover_framing_parity(tmp_path):
    """export_clean_frame() with clip_layout matches export_vertical() pixel-for-pixel at t=mid."""
    from tools.edit import export_clean_frame

    src = tmp_path / "parity_src.mp4"
    dest_vid = tmp_path / "parity_out.mp4"
    dest_cov = tmp_path / "parity_cov.jpg"
    subprocess.check_call(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0x183080:s=1280x720:d=2:r=30",
            "-f", "lavfi", "-i", "color=c=0x30C060:s=320x240:d=2:r=30",
            "-f", "lavfi", "-i", "color=c=0xE0D040:s=300x300:d=2:r=30",
            "-f", "lavfi", "-i", "sine=f=440:d=2",
            "-filter_complex", "[0:v][1:v]overlay=0:0[s1];[s1][2:v]overlay=520:200[outv]",
            "-map", "[outv]", "-map", "3:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ov = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.333}
    clip_layout = {
        "has_facecam": True,
        "base_overlay": ov,
        "quadrant": "TL",
        "has_border": True,
        "segments": [{
            "start": 0.0,
            "end": 2.0,
            "mode": "split_stack",
            "state": "corner_cam",
            "overlay": ov,
            "is_zoom": False,
            "face_box": None,
            "face_center": None,
            "chat_box": None,
            "bottom_crop": (360, 0, 674, 720),
            "frames": [],
        }],
    }
    export_vertical(src, dest_vid, "gameplay_stack", "", [], facecam=ov, keep_chat=True, clip_layout=clip_layout)
    export_clean_frame(src, dest_cov, "gameplay_stack", 1.0, facecam=ov, keep_chat=True, clip_layout=clip_layout)

    vid_arr = _frame_array(dest_vid, tmp_path, "parity_vid_mid.jpg", 1.0).astype(np.float32)
    cov_arr = np.asarray(Image.open(dest_cov).convert("RGB")).astype(np.float32)
    assert vid_arr.shape == cov_arr.shape
    mean_diff = float(np.mean(np.abs(vid_arr - cov_arr)))
    assert mean_diff < 12.0, f"Video/cover parity drifted: mean_diff={mean_diff:.2f}"
