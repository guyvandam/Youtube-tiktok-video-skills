"""3-track episode audio mixer and FFmpeg -16 LUFS mastering pipeline for Interview Videos v4."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import numpy as np
import soundfile as sf

from interview_videos.v4.sfx import SR, build_sfx_track, synthesize_ambient_bed

_LOUDNORM_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.DOTALL)


def _resample_stereo_fft(data: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    """Bandlimited FFT resampling of 2D stereo array (N, 2) from src_sr to dst_sr."""
    if src_sr == dst_sr or data.shape[0] == 0:
        return data.astype(np.float64, copy=False)

    src_len = data.shape[0]
    pad = min(1024, src_len)
    padded = np.pad(data.astype(np.float64, copy=False), ((pad, pad), (0, 0)), mode="constant")
    padded_len = padded.shape[0]
    new_padded_len = max(1, int(round(padded_len * dst_sr / src_sr)))

    spec = np.fft.rfft(padded, axis=0)
    target_bins = new_padded_len // 2 + 1
    out_spec = np.zeros((target_bins, data.shape[1]), dtype=np.complex128)
    copy_bins = min(spec.shape[0], target_bins)
    out_spec[:copy_bins] = spec[:copy_bins]
    # Preserve Nyquist energy symmetry when upsampling from even length
    if padded_len % 2 == 0 and copy_bins == spec.shape[0] and target_bins > copy_bins:
        out_spec[copy_bins - 1] *= 0.5

    resampled = np.fft.irfft(out_spec, n=new_padded_len, axis=0) * (new_padded_len / padded_len)
    pad_out = int(round(pad * dst_sr / src_sr))
    expected_len = int(round(src_len * dst_sr / src_sr))
    return resampled[pad_out : pad_out + expected_len]


def _load_voice_stereo_48k(voice_wav: Path, target_samples: int) -> np.ndarray:
    """Load voice WAV, convert to stereo, resample to 48 kHz, and fit exact target length."""
    data, src_sr = sf.read(str(voice_wav), always_2d=True, dtype="float64")
    if data.shape[1] == 1:
        stereo = np.repeat(data, 2, axis=1)
    else:
        stereo = data[:, :2]

    stereo = _resample_stereo_fft(stereo, src_sr=src_sr, dst_sr=SR)

    out = np.zeros((target_samples, 2), dtype=np.float64)
    copy_n = min(stereo.shape[0], target_samples)
    if copy_n > 0:
        out[:copy_n] = stereo[:copy_n]
        # Apply tiny anti-click fade if voice was truncated at target_samples
        if stereo.shape[0] > target_samples:
            fade_n = min(int(round(0.005 * SR)), copy_n)
            if fade_n > 1:
                ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fade_n, endpoint=True)))
                out[copy_n - fade_n : copy_n] *= ramp[:, None]
    return out


def _build_ducking_envelope(
    n_samples: int,
    pause_windows: Sequence[tuple[float, float]],
    sr: int = SR,
    speech_db: float = -24.0,
    pause_db: float = -19.0,
    ramp_s: float = 0.25,
) -> np.ndarray:
    """Build smooth gain envelope: -24 dB under speech, rising smoothly over 0.25s to -19 dB in pauses."""
    blend = np.zeros(n_samples, dtype=np.float64)
    ramp_n = max(1, int(round(ramp_s * sr)))

    for start_s, end_s in pause_windows:
        if end_s <= start_s:
            continue
        s_idx = max(0, int(round(start_s * sr)))
        e_idx = min(n_samples, int(round(end_s * sr)))
        if e_idx <= s_idx:
            continue

        win_len = e_idx - s_idx
        local_ramp = min(ramp_n, win_len // 2)
        window_env = np.ones(win_len, dtype=np.float64)
        if local_ramp > 1:
            up = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, local_ramp, endpoint=True)))
            down = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, local_ramp, endpoint=True)))
            window_env[:local_ramp] = up
            window_env[-local_ramp:] = down
        blend[s_idx:e_idx] = np.maximum(blend[s_idx:e_idx], window_env)

    gain_db = speech_db + (pause_db - speech_db) * blend
    return 10.0 ** (gain_db / 20.0)


def _run_loudnorm_analysis(wav_path: Path) -> dict[str, str]:
    """Run FFmpeg loudnorm measurement pass and return parsed JSON fields."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(wav_path),
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
        "-f",
        "null",
        os.devnull,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm analysis failed ({proc.returncode}): {proc.stderr[-600:]}")

    matches = _LOUDNORM_JSON_RE.findall(proc.stderr)
    if not matches:
        raise RuntimeError(f"Could not parse FFmpeg loudnorm JSON output: {proc.stderr[-600:]}")
    return json.loads(matches[-1])


def probe_audio_metrics(wav_path: Path) -> dict[str, float]:
    """Measure integrated LUFS (via FFmpeg loudnorm), sample peak dBFS, and exact duration."""
    wav_path = Path(wav_path)
    data, sr = sf.read(str(wav_path), always_2d=True, dtype="float64")
    if not np.all(np.isfinite(data)):
        raise RuntimeError(f"Non-finite audio samples detected in {wav_path}")

    duration_s = float(data.shape[0] / sr) if sr > 0 else 0.0
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    max_peak_db = float(20.0 * np.log10(max(peak, 1e-12)))

    stats = _run_loudnorm_analysis(wav_path)
    raw_i = str(stats.get("input_i", "-70.0")).strip().lower()
    if raw_i in ("-inf", "inf", "nan"):
        integrated_lufs = -70.0
    else:
        integrated_lufs = float(raw_i)

    return {
        "integrated_lufs": integrated_lufs,
        "max_peak_db": max_peak_db,
        "duration_s": duration_s,
    }


def mix_episode_audio(
    voice_wav: Path,
    duration_s: float,
    sfx_events: Iterable[Mapping[str, object]],
    pause_windows: Sequence[tuple[float, float]],
    track: str,
    out_wav: Path,
) -> dict[str, float]:
    """Mix voice, ducked ambient bed, and timed SFX; master via two-pass FFmpeg loudnorm."""
    voice_wav = Path(voice_wav)
    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    target_samples = int(round(duration_s * SR))
    if target_samples <= 0:
        raise ValueError(f"duration_s must be positive, got {duration_s}")

    voice = _load_voice_stereo_48k(voice_wav, target_samples=target_samples)
    bed = synthesize_ambient_bed(duration_s, sr=SR, track=track).astype(np.float64)
    duck_env = _build_ducking_envelope(target_samples, pause_windows=pause_windows, sr=SR)
    sfx = build_sfx_track(duration_s, events=sfx_events, sr=SR).astype(np.float64)

    premix = voice + bed * duck_env[:, None] + sfx
    if not np.all(np.isfinite(premix)):
        raise RuntimeError("Premix audio contains non-finite samples")

    # Gentle headroom guard if pre-master peaks exceed 0.99
    pre_peak = float(np.max(np.abs(premix)))
    if pre_peak > 0.99:
        premix = premix * (0.95 / pre_peak)

    with tempfile.TemporaryDirectory(prefix="v4_audio_mix_") as tmpdir:
        pre_wav = Path(tmpdir) / "premix.wav"
        sf.write(str(pre_wav), premix.astype(np.float32), SR, subtype="FLOAT")

        # Pass 1: measure loudness parameters on premix
        measured = _run_loudnorm_analysis(pre_wav)
        in_i = str(measured.get("input_i", "-24.0")).strip()
        in_tp = str(measured.get("input_tp", "-2.0")).strip()
        in_lra = str(measured.get("input_lra", "7.0")).strip()
        in_thresh = str(measured.get("input_thresh", "-34.0")).strip()
        offset = str(measured.get("target_offset", "0.0")).strip()

        use_linear = all(
            v.lower() not in ("-inf", "inf", "nan")
            for v in (in_i, in_tp, in_lra, in_thresh, offset)
        )
        if use_linear:
            ln_filter = (
                f"loudnorm=I=-16:TP=-1.5:LRA=11"
                f":measured_I={in_i}:measured_TP={in_tp}"
                f":measured_LRA={in_lra}:measured_thresh={in_thresh}"
                f":offset={offset}:linear=true"
            )
        else:
            ln_filter = "loudnorm=I=-16:TP=-1.5:LRA=11"

        # Resample back to 48 kHz after loudnorm's 192 kHz internal processing,
        # guard against rare resample inter-sample bounce above -1.1 dBFS, and lock exact length
        af_chain = (
            f"{ln_filter},"
            f"aresample={SR},"
            f"alimiter=limit=0.88:attack=2:release=40:level=false,"
            f"apad=whole_len={target_samples},"
            f"atrim=end_sample={target_samples}"
        )

        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-nostats",
            "-i",
            str(pre_wav),
            "-af",
            af_chain,
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg loudnorm master pass failed ({proc.returncode}): {proc.stderr[-600:]}")

    # Verify finite non-clipping output and return final measured metrics
    metrics = probe_audio_metrics(out_wav)
    if metrics["max_peak_db"] > -1.0:
        raise RuntimeError(
            f"Mastered audio peak {metrics['max_peak_db']:.2f} dBFS exceeds -1.0 dBFS ceiling"
        )
    return metrics
