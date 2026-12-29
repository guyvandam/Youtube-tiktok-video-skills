"""Procedural editorial micro-SFX and evolving ambient pad synthesis (48 kHz, pure NumPy)."""

from __future__ import annotations

from typing import Iterable, Mapping

import numpy as np

SR: int = 48000
SFX_KINDS: tuple[str, ...] = (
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

# Legacy single-chord reference (first chord of each track's 4-bar progression)
TRACK_CHORDS: dict[str, tuple[float, ...]] = {
    "quant": (73.42, 110.0, 174.61, 261.63, 329.63),    # Dmin9
    "finance": (55.0, 110.0, 164.81, 246.94, 261.63),   # Amin9
    "coding": (65.41, 130.81, 155.56, 233.08, 293.66),  # Cmin9
}

# Evolving 4-bar chord progressions per track (Hz)
TRACK_PROGRESSIONS: dict[str, tuple[tuple[float, ...], ...]] = {
    # Warm sepia jazz-minor (Amin9 -> Fmaj9 -> Dmin9 -> Emin9)
    "finance": (
        (55.00, 110.00, 164.81, 246.94, 261.63),
        (87.31, 130.81, 164.81, 220.00, 329.63),
        (73.42, 110.00, 174.61, 261.63, 329.63),
        (82.41, 123.47, 164.81, 246.94, 293.66),
    ),
    # Cool midnight ambient (Dmin9 -> Bbmaj9 -> Gmin9 -> A7sus4)
    "quant": (
        (73.42, 110.00, 174.61, 261.63, 329.63),
        (58.27, 116.54, 174.61, 220.00, 261.63),
        (98.00, 146.83, 174.61, 233.08, 293.66),
        (55.00, 110.00, 146.83, 196.00, 293.66),
    ),
    # Sleek minimal dark-synth pulse (Cmin9 -> Abmaj7 -> Fmin9 -> Gmin7)
    "coding": (
        (65.41, 130.81, 155.56, 233.08, 293.66),
        (103.83, 155.56, 196.00, 261.63, 311.13),
        (87.31, 130.81, 155.56, 207.65, 261.63),
        (98.00, 146.83, 174.61, 233.08, 293.66),
    ),
}

_TRACK_BAR_SECONDS: dict[str, float] = {
    "finance": 2.6,
    "quant": 2.8,
    "coding": 2.4,
}


def _apply_edge_taper(
    wave: np.ndarray,
    sr: int,
    attack_ms: float = 2.0,
    release_ms: float = 4.0,
) -> np.ndarray:
    """Apply smooth raised-cosine edge fades to prevent start/end clicks."""
    n = len(wave)
    if n == 0:
        return wave
    out = wave.copy()
    n_att = min(int(round(attack_ms * 1e-3 * sr)), n // 2)
    n_rel = min(int(round(release_ms * 1e-3 * sr)), n - n_att)
    if n_att > 1:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, n_att, endpoint=True)))
        out[:n_att] *= ramp
    if n_rel > 1:
        ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, n_rel, endpoint=True)))
        out[-n_rel:] *= ramp
    return out


def _normalize_peak(wave: np.ndarray, target_peak: float) -> np.ndarray:
    peak = float(np.max(np.abs(wave))) if wave.size else 0.0
    if peak <= 1e-12:
        return wave
    return wave * (target_peak / peak)


def _synth_pop(sr: int) -> np.ndarray:
    """Smooth pitch-swept sine/triangle bubble 240Hz -> 580Hz, 70ms."""
    dur = 0.070
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = t / dur
    freq = 240.0 * (580.0 / 240.0) ** (u ** 0.78)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    sine = np.sin(phase)
    triangle = (2.0 / np.pi) * np.arcsin(np.clip(sine, -1.0, 1.0))
    tone = 0.75 * sine + 0.25 * triangle
    env = np.exp(-t / 0.022)
    wave = _apply_edge_taper(tone * env, sr, attack_ms=3.0, release_ms=9.0)
    return _normalize_peak(wave, 0.78)


def _synth_whoosh(sr: int) -> np.ndarray:
    """Deterministic seeded pink-ish filtered noise sweep with smooth rise/fall, 240ms."""
    dur = 0.240
    n = int(round(dur * sr))
    rng = np.random.default_rng(42)
    white = rng.standard_normal(n)

    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    pink_gain = np.where(freqs > 0.0, 1.0 / np.sqrt(np.maximum(freqs, 30.0)), 0.0)
    pink_gain *= 1.0 / (1.0 + (freqs / 3200.0) ** 4)
    pink_spec = spec * pink_gain

    u = np.arange(n, dtype=np.float64) / max(n - 1, 1)
    sweep_shape = np.sin(np.pi * u) ** 1.25
    target_fc = 300.0 + 1500.0 * sweep_shape + 100.0 * u
    log_target = np.log2(target_fc)

    band_centers = np.array([280.0, 520.0, 920.0, 1450.0, 2000.0], dtype=np.float64)
    log_freqs = np.log2(np.maximum(freqs, 1.0))
    out = np.zeros(n, dtype=np.float64)

    for fc in band_centers:
        log_fc = np.log2(fc)
        band_resp = np.exp(-0.5 * ((log_freqs - log_fc) / 0.55) ** 2)
        band_resp[0] = 0.0
        band_sig = np.fft.irfft(pink_spec * band_resp, n=n)
        time_weight = np.exp(-0.5 * ((log_target - log_fc) / 0.65) ** 2)
        out += band_sig * time_weight

    env = (u ** 1.25) * ((1.0 - u) ** 1.65)
    env_max = float(np.max(env))
    if env_max > 0.0:
        env /= env_max
    wave = _apply_edge_taper(out * env, sr, attack_ms=5.0, release_ms=12.0)
    return _normalize_peak(wave, 0.75)


def _synth_tick(sr: int) -> np.ndarray:
    """Crisp woodblock/clock click (1200Hz + 2400Hz damped sine transient), 35ms."""
    dur = 0.035
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    tone = (
        0.72 * np.sin(2.0 * np.pi * 1200.0 * t) * np.exp(-t / 0.0055)
        + 0.45 * np.sin(2.0 * np.pi * 2400.0 * t) * np.exp(-t / 0.0034)
        + 0.16 * np.sin(2.0 * np.pi * 3680.0 * t) * np.exp(-t / 0.0020)
    )
    wave = _apply_edge_taper(tone, sr, attack_ms=1.0, release_ms=4.0)
    return _normalize_peak(wave, 0.80)


def _synth_chime(sr: int) -> np.ndarray:
    """Warm two-note harmonic bell (587.33Hz D5 + 880.0Hz A5), 380ms."""
    dur = 0.380
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr

    def _bell(t_rel: np.ndarray, f0: float) -> np.ndarray:
        active = t_rel >= 0.0
        tr = np.maximum(t_rel, 0.0)
        att = 1.0 - np.exp(-tr / 0.0035)
        body = (
            1.00 * np.sin(2.0 * np.pi * f0 * tr) * np.exp(-tr / 0.145)
            + 0.24 * np.sin(2.0 * np.pi * (2.0 * f0) * tr) * np.exp(-tr / 0.085)
            + 0.08 * np.sin(2.0 * np.pi * (3.0 * f0) * tr) * np.exp(-tr / 0.045)
        )
        return np.where(active, att * body, 0.0)

    note1 = _bell(t, 587.33)
    note2 = _bell(t - 0.055, 880.0)
    tone = 0.72 * note1 + 0.80 * note2
    wave = _apply_edge_taper(tone, sr, attack_ms=3.0, release_ms=35.0)
    return _normalize_peak(wave, 0.82)


def _synth_thud(sr: int) -> np.ndarray:
    """Muted low damped sine 135Hz -> 65Hz, 120ms."""
    dur = 0.120
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    freq = 65.0 + 70.0 * np.exp(-t / 0.028)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    tone = (
        np.sin(phase) * np.exp(-t / 0.032)
        + 0.15 * np.sin(2.0 * phase) * np.exp(-t / 0.014)
    )
    wave = _apply_edge_taper(tone, sr, attack_ms=2.5, release_ms=12.0)
    return _normalize_peak(wave, 0.84)


def _synth_click(sr: int) -> np.ndarray:
    """Short crisp mechanical transient 1800Hz + 3200Hz, 22ms."""
    dur = 0.022
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    tone = (
        0.70 * np.sin(2.0 * np.pi * 1800.0 * t) * np.exp(-t / 0.0032)
        + 0.50 * np.sin(2.0 * np.pi * 3200.0 * t) * np.exp(-t / 0.0020)
    )
    wave = _apply_edge_taper(tone, sr, attack_ms=0.8, release_ms=3.0)
    return _normalize_peak(wave, 0.78)


def _synth_stamp(sr: int) -> np.ndarray:
    """Punchy rubber-stamp slam (95Hz -> 48Hz impact thump + crisp paper slap), 160ms."""
    dur = 0.160
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Low impact body: 95Hz -> 48Hz exponential drop
    freq = 48.0 + 47.0 * np.exp(-t / 0.026)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    thump = (
        1.00 * np.sin(phase) * np.exp(-t / 0.044)
        + 0.30 * np.sin(2.0 * phase) * np.exp(-t / 0.018)
        + 0.18 * np.sin(2.0 * np.pi * 210.0 * t) * np.exp(-t / 0.012)
    )

    # Crisp short paper slap transient (deterministic band-limited noise burst)
    rng = np.random.default_rng(107)
    noise = rng.standard_normal(n)
    spec = np.fft.rfft(noise)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    bp = (
        1.0
        / (1.0 + (650.0 / np.maximum(freqs, 1.0)) ** 4)
        * (1.0 / (1.0 + (freqs / 4400.0) ** 4))
    )
    bp[0] = 0.0
    slap_noise = np.fft.irfft(spec * bp, n=n)
    slap_env = np.exp(-t / 0.009) + 0.25 * np.exp(-np.maximum(t - 0.007, 0.0) / 0.006)
    slap = _normalize_peak(slap_noise * slap_env, 0.65)

    combined = 0.85 * _normalize_peak(thump, 1.0) + 0.55 * slap
    wave = _apply_edge_taper(combined, sr, attack_ms=1.2, release_ms=14.0)
    return _normalize_peak(wave, 0.86)


def _synth_draw(sr: int) -> np.ndarray:
    """Soft airy chalk/marker sweep for curves, regression lines, and thresholds, 190ms."""
    dur = 0.190
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = np.arange(n, dtype=np.float64) / max(n - 1, 1)

    rng = np.random.default_rng(211)
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    log_freqs = np.log2(np.maximum(freqs, 1.0))

    # Gentle upward chalk/marker grain sweep 850Hz -> 2500Hz
    target_fc = 850.0 * (2500.0 / 850.0) ** (u ** 0.85)
    log_target = np.log2(target_fc)
    band_centers = np.array([800.0, 1250.0, 1850.0, 2600.0], dtype=np.float64)

    grain = np.zeros(n, dtype=np.float64)
    for fc in band_centers:
        log_fc = np.log2(fc)
        resp = np.exp(-0.5 * ((log_freqs - log_fc) / 0.48) ** 2)
        resp[0] = 0.0
        band_sig = np.fft.irfft(spec * resp, n=n)
        weight = np.exp(-0.5 * ((log_target - log_fc) / 0.62) ** 2)
        grain += band_sig * weight

    # Subtle airy friction shimmer
    shimmer_freq = 1450.0 + 650.0 * u
    shimmer_phase = 2.0 * np.pi * np.cumsum(shimmer_freq) / sr
    shimmer = 0.14 * np.sin(shimmer_phase)

    env = (u ** 0.9) * ((1.0 - u) ** 1.15)
    env_max = float(np.max(env))
    if env_max > 0.0:
        env /= env_max

    raw = (_normalize_peak(grain, 1.0) + shimmer) * env
    wave = _apply_edge_taper(raw, sr, attack_ms=6.0, release_ms=16.0)
    return _normalize_peak(wave, 0.72)


def _synth_riser(sr: int) -> np.ndarray:
    """Subtle smooth upward harmonic swell leading into reveals, 420ms."""
    dur = 0.420
    n = int(round(dur * sr))
    u = np.arange(n, dtype=np.float64) / max(n - 1, 1)

    # Smooth exponential upward harmonic triad sweep (A3/E4/A4 -> A4/E5/A5)
    sweep_mult = 2.0 ** (u ** 1.15)
    base_freqs = (220.0, 329.63, 440.0)
    base_weights = (0.55, 0.35, 0.25)

    tone = np.zeros(n, dtype=np.float64)
    for f0, w in zip(base_freqs, base_weights):
        inst_f = f0 * sweep_mult
        phase = 2.0 * np.pi * np.cumsum(inst_f) / sr
        tone += w * (np.sin(phase) + 0.18 * np.sin(2.0 * phase))

    # Soft filtered air swell
    rng = np.random.default_rng(313)
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    air_resp = (
        1.0
        / (1.0 + (700.0 / np.maximum(freqs, 1.0)) ** 3)
        * (1.0 / (1.0 + (freqs / 3600.0) ** 3))
    )
    air_resp[0] = 0.0
    air = _normalize_peak(np.fft.irfft(spec * air_resp, n=n), 0.28)

    # Smooth crescendo peaking around u=0.88 then tapering cleanly
    rise = u ** 1.9
    tail = np.where(u > 0.88, np.cos(0.5 * np.pi * (u - 0.88) / 0.12) ** 2, 1.0)
    env = rise * tail

    raw = (_normalize_peak(tone, 1.0) + air) * env
    wave = _apply_edge_taper(raw, sr, attack_ms=14.0, release_ms=26.0)
    return _normalize_peak(wave, 0.76)


def synthesize_sfx(kind: str, sr: int = SR) -> np.ndarray:
    """Synthesize a deterministic 1D float32 micro-SFX waveform."""
    builders = {
        "pop": _synth_pop,
        "whoosh": _synth_whoosh,
        "tick": _synth_tick,
        "chime": _synth_chime,
        "thud": _synth_thud,
        "click": _synth_click,
        "stamp": _synth_stamp,
        "draw": _synth_draw,
        "riser": _synth_riser,
    }
    if kind not in builders:
        raise ValueError(f"Unknown SFX kind {kind!r}; expected one of {SFX_KINDS}")
    wave = builders[kind](sr)
    return np.clip(wave, -1.0, 1.0).astype(np.float32)


def synthesize_ambient_bed(
    duration_s: float,
    sr: int = SR,
    track: str = "quant",
) -> np.ndarray:
    """Synthesize an evolving warm editorial Rhodes/felt-pad 4-bar chord bed (float32, (n, 2))."""
    n_samples = max(0, int(round(duration_s * sr)))
    if n_samples == 0:
        return np.zeros((0, 2), dtype=np.float32)

    key = track.lower()
    if key not in TRACK_PROGRESSIONS:
        key = "quant"

    chords = TRACK_PROGRESSIONS[key]
    bar_s = _TRACK_BAR_SECONDS[key]
    weights = (0.34, 0.24, 0.19, 0.13, 0.10)

    bar_n = max(1, int(round(bar_s * sr)))
    xfade_n = min(int(round(0.36 * sr)), bar_n // 3)
    n_bars = int(np.ceil(n_samples / bar_n)) + 1

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    for bar_idx in range(n_bars):
        chord = chords[bar_idx % len(chords)]
        start_idx = max(0, bar_idx * bar_n - xfade_n // 2)
        end_idx = min(n_samples, (bar_idx + 1) * bar_n + xfade_n // 2)
        if start_idx >= end_idx:
            continue

        seg_n = end_idx - start_idx
        t_abs = np.arange(start_idx, end_idx, dtype=np.float64) / sr
        t_local = np.maximum(0.0, t_abs - bar_idx * bar_s)

        # Smooth overlap-add raised-cosine crossfade window between bars
        win = np.ones(seg_n, dtype=np.float64)
        if bar_idx > 0 and xfade_n > 1:
            fi_n = min(xfade_n, seg_n)
            win[:fi_n] *= 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fi_n, endpoint=True)))
        if end_idx < n_samples and xfade_n > 1:
            fo_n = min(xfade_n, seg_n)
            win[-fo_n:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fo_n, endpoint=True)))

        # Track-specific editorial articulation envelope
        if key == "finance":
            # Warm sepia Rhodes electric-piano bloom + gentle tine decay
            bar_env = 0.62 + 0.38 * np.exp(-t_local / 0.95)
            tine_decay = 0.22 * np.exp(-t_local / 0.42)
        elif key == "coding":
            # Sleek minimal dark-synth pulse (2 pulses per bar)
            pulse_hz = 2.0 / bar_s
            bar_env = 0.80 + 0.16 * (0.5 + 0.5 * np.cos(2.0 * np.pi * pulse_hz * t_local))
            tine_decay = 0.10 * np.exp(-t_local / 0.55)
        else:
            # Cool midnight ambient felt-pad with slow crystalline bloom
            bar_env = 0.78 + 0.22 * np.sin(np.pi * np.clip(t_local / bar_s, 0.0, 1.0))
            tine_decay = 0.14 * np.exp(-t_local / 0.65)

        seg_l = np.zeros(seg_n, dtype=np.float64)
        seg_r = np.zeros(seg_n, dtype=np.float64)

        for v_idx, (f0, w) in enumerate(zip(chord, weights)):
            detune = 0.0021 * (1.0 if (v_idx + bar_idx) % 2 == 0 else -1.0)
            f_l = f0 * (1.0 - detune)
            f_r = f0 * (1.0 + detune)
            phase_off = v_idx * 1.13 + bar_idx * 0.47
            lfo_rate = 0.09 + 0.025 * v_idx
            harm2 = 0.11 + 0.07 * np.sin(2.0 * np.pi * lfo_rate * t_abs + phase_off) + tine_decay
            harm3 = 0.035 * tine_decay

            seg_l += w * (
                np.sin(2.0 * np.pi * f_l * t_abs + phase_off)
                + harm2 * np.sin(2.0 * np.pi * (2.0 * f_l) * t_abs + 0.5 * phase_off)
                + harm3 * np.sin(2.0 * np.pi * (3.0 * f_l) * t_abs)
            )
            seg_r += w * (
                np.sin(2.0 * np.pi * f_r * t_abs + phase_off + 0.38)
                + harm2 * np.sin(2.0 * np.pi * (2.0 * f_r) * t_abs + 0.5 * phase_off + 0.38)
                + harm3 * np.sin(2.0 * np.pi * (3.0 * f_r) * t_abs + 0.22)
            )

        scale = win * bar_env
        left[start_idx:end_idx] += seg_l * scale
        right[start_idx:end_idx] += seg_r * scale

    # Gentle stereo shimmer LFO
    t = np.arange(n_samples, dtype=np.float64) / sr
    shimmer_l = 0.90 + 0.08 * np.sin(2.0 * np.pi * 0.13 * t) + 0.02 * np.sin(2.0 * np.pi * 0.41 * t)
    shimmer_r = 0.90 + 0.08 * np.sin(2.0 * np.pi * 0.13 * t + 1.35) + 0.02 * np.sin(2.0 * np.pi * 0.41 * t + 0.5)
    stereo = np.stack([left * shimmer_l, right * shimmer_r], axis=1)

    # Normalize safely well below 0.55 peak (zero clipping)
    peak = float(np.max(np.abs(stereo)))
    if peak > 1e-12:
        stereo *= 0.48 / peak

    # Soft fade-in (0.6s) and fade-out (1.0s), clamped if duration is very short
    fade_in_n = min(int(round(0.6 * sr)), n_samples // 2)
    fade_out_n = min(int(round(1.0 * sr)), n_samples - fade_in_n)
    if fade_in_n > 1:
        fi = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_in_n, endpoint=True)))
        stereo[:fade_in_n] *= fi[:, None]
    if fade_out_n > 1:
        fo = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fade_out_n, endpoint=True)))
        stereo[-fade_out_n:] *= fo[:, None]

    return stereo.astype(np.float32)


def build_sfx_track(
    duration_s: float,
    events: Iterable[Mapping[str, object]],
    sr: int = SR,
) -> np.ndarray:
    """Place timed SFX events onto a stereo 48 kHz float32 track without clipping."""
    n_samples = max(0, int(round(duration_s * sr)))
    if n_samples == 0:
        return np.zeros((0, 2), dtype=np.float32)

    buf = np.zeros((n_samples, 2), dtype=np.float64)
    cache: dict[str, np.ndarray] = {}

    for ev in events:
        kind = str(ev["kind"])
        time_s = float(ev.get("time", 0.0))
        gain_db = float(ev.get("gain_db", -10.0))
        pan = float(np.clip(float(ev.get("pan", 0.0)), -1.0, 1.0))

        if kind not in cache:
            cache[kind] = synthesize_sfx(kind, sr=sr).astype(np.float64)
        wave = cache[kind]

        start = int(round(time_s * sr))
        end = start + len(wave)
        if end <= 0 or start >= n_samples:
            continue

        src_start = max(0, -start)
        dst_start = max(0, start)
        dst_end = min(n_samples, end)
        count = dst_end - dst_start
        if count <= 0:
            continue

        gain_lin = 10.0 ** (gain_db / 20.0)
        l_gain = gain_lin * np.sqrt(0.5 * (1.0 - pan)) * np.sqrt(2.0)
        r_gain = gain_lin * np.sqrt(0.5 * (1.0 + pan)) * np.sqrt(2.0)

        seg = wave[src_start : src_start + count]
        buf[dst_start:dst_end, 0] += seg * l_gain
        buf[dst_start:dst_end, 1] += seg * r_gain

    peak = float(np.max(np.abs(buf)))
    if peak > 0.98:
        buf = 0.98 * np.tanh(buf / 0.98)

    return buf.astype(np.float32)
