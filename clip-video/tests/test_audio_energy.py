import math
import struct
import wave

from tools.audio_energy import audio_peaks


def write_tone(path, freq, seconds=3, burst_at=1.5, burst_amp=20000, base_amp=200):
    rate = 16000
    with wave.open(str(path), "w") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(rate)
        frames = []
        for i in range(rate * seconds):
            t = i / rate
            amp = burst_amp if abs(t - burst_at) < 0.05 else base_amp
            frames.append(struct.pack("<h", int(amp * math.sin(2 * math.pi * freq * t))))
        fh.writeframes(b"".join(frames))


def test_voice_burst_is_detected(tmp_path):
    wav = tmp_path / "voice.wav"
    write_tone(wav, 800)
    peaks = audio_peaks(wav)
    assert any(abs(p["t"] - 1.5) < 0.3 for p in peaks)


def test_low_rumble_burst_is_ignored(tmp_path):
    wav = tmp_path / "rumble.wav"
    write_tone(wav, 80)
    peaks = audio_peaks(wav)
    assert peaks == []


def test_chunked_scan_still_finds_late_burst(tmp_path):
    wav = tmp_path / "late.wav"
    write_tone(wav, 800, seconds=35, burst_at=32.0)
    peaks = audio_peaks(wav)
    assert any(abs(p["t"] - 32.0) < 0.4 for p in peaks)


def test_strong_voice_spike_tagged_while_moderate_spike_is_not(tmp_path):
    strong_wav = tmp_path / "strong.wav"
    write_tone(strong_wav, 800, seconds=3, burst_at=1.5, burst_amp=20000, base_amp=200)
    strong_peaks = audio_peaks(strong_wav)
    burst_strong = [p for p in strong_peaks if abs(p["t"] - 1.5) < 0.3]
    assert burst_strong
    assert any(p.get("strong") is True for p in burst_strong)

    moderate_wav = tmp_path / "moderate.wav"
    # With 0.1s burst split across two 0.25s hops (20% duty cycle each):
    # base_amp=1000 -> rms ~707; burst_amp=6000 -> hop rms ~2000 (~2.83x baseline, >1000, <=2500)
    write_tone(moderate_wav, 800, seconds=3, burst_at=1.5, burst_amp=6000, base_amp=1000)
    moderate_peaks = audio_peaks(moderate_wav)
    burst_moderate = [p for p in moderate_peaks if abs(p["t"] - 1.5) < 0.3]
    assert burst_moderate
    assert all(not p.get("strong") for p in burst_moderate)
