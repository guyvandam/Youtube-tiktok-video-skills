import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def sample_frames(video_path: Path, dest_dir: Path, fps: float = 1.0) -> list[Path]:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    pattern = dest_dir / "frame_%06d.jpg"
    subprocess.check_call(
        ["ffmpeg", "-y", "-i", str(video_path), "-vf", f"fps={fps}", str(pattern)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return sorted(dest_dir.glob("frame_*.jpg"))


def sample_peak_frames(video_path: Path, dest_dir: Path, peaks: list[float]) -> list[Path]:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for index, peak in enumerate(peaks):
        dest = dest_dir / f"peak_{index:04d}.jpg"
        try:
            subprocess.check_call(
                [
                    "ffmpeg", "-y", "-ss", str(max(0.0, float(peak))), "-i", str(video_path),
                    "-frames:v", "1", str(dest),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except (subprocess.CalledProcessError, TypeError, ValueError):
            continue
        if dest.exists():
            written.append(dest)
    return written


def frame_signals(frame_paths: list[Path]) -> list[dict]:
    signals = []
    prev = None
    for index, path in enumerate(frame_paths):
        arr = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
        if prev is not None:
            delta = float(np.mean(np.abs(arr - prev)))
            if delta >= 18.0:
                signals.append({"t": float(index), "kind": "frames"})
        prev = arr
    return signals
