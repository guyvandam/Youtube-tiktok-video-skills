import math
import struct
import subprocess
import wave

import pytest

from tools.audio_energy import audio_peaks
from tools.frames import sample_frames
from tools.scan import language_or_stop
from tools.validate import ClipStop


def write_wav(path, seconds=3, burst_at=1.5):
    rate = 16000
    with wave.open(str(path), "w") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(rate)
        frames = []
        for i in range(rate * seconds):
            t = i / rate
            amp = 20000 if abs(t - burst_at) < 0.05 else 200
            frames.append(struct.pack("<h", int(amp * math.sin(2 * math.pi * 440 * t))))
        fh.writeframes(b"".join(frames))


def test_audio_peaks_finds_burst(tmp_path):
    wav = tmp_path / "a.wav"
    write_wav(wav)
    peaks = audio_peaks(wav)
    assert any(abs(p["t"] - 1.5) < 0.3 for p in peaks)


def test_sample_frames_at_least_one_per_second(tmp_path):
    video = tmp_path / "proxy.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x240:d=3",
        "-r", "10", str(video)
    ])
    frames = sample_frames(video, tmp_path / "frames", fps=1.0)
    assert len(frames) >= 3


def test_non_english_transcript_stops():
    with pytest.raises(ClipStop, match="Speech is not English"):
        language_or_stop({"language": "es", "segments": []})
