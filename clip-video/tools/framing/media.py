"""Read frames from a clip and split it into shots at hard cuts."""

import subprocess
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

SAMPLE_FPS = 4
SAMPLE_WIDTH = 960
CUT_SIZE = (96, 54)
CUT_AREAS = (3, 3)
CUT_MIN_CHANGE = 5.0
AREA_MIN_CHANGE = 12.0
CUT_RATIO = 4.0
MIN_SHOT_S = 0.3


@dataclass
class Shot:
    """A stretch without a hard cut. ``frames`` are BGR samples at SAMPLE_WIDTH."""

    start: float
    end: float
    frames: list[np.ndarray]

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Clip:
    width: int
    height: int
    duration: float
    shots: list[Shot]


def _probe(path: Path) -> tuple[int, int, float, float]:
    cap = cv2.VideoCapture(str(path))
    try:
        width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps, count = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
    finally:
        cap.release()
    if width <= 0 or height <= 0 or fps <= 0 or count <= 0:
        raise ValueError(f"Cannot read video: {path}")
    return width, height, fps, count / fps


def _decode(path: Path, fps: float, width: int, height: int, pix_fmt: str):
    channels = 3 if pix_fmt == "bgr24" else 1
    size = width * height * channels
    shape = (height, width, 3) if channels == 3 else (height, width)
    process = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-i", str(path), "-an",
            "-vf", f"setpts=PTS-STARTPTS,fps={fps},scale={width}:{height}:flags=area",
            "-f", "rawvideo", "-pix_fmt", pix_fmt, "-",
        ],
        stdout=subprocess.PIPE,
    )
    with process:
        while len(data := process.stdout.read(size)) == size:
            yield np.frombuffer(data, np.uint8).reshape(shape)
    if process.returncode:
        raise RuntimeError(f"ffmpeg could not decode {path}")


def _jumps(changes: np.ndarray, fps: float, min_change: float) -> np.ndarray:
    """How far each change stands out from the changes around it. 0: it does not.

    Fast gameplay keeps the level high for many frames, so it is not a jump.
    """
    reach = max(2, round(fps / 4))
    jumps = np.zeros(len(changes))
    for i, change in enumerate(changes):
        if change < min_change:
            continue
        around = np.concatenate([changes[max(0, i - reach) : i], changes[i + 1 : i + 1 + reach]])
        level = float(np.median(around)) if around.size else 0.0
        if change >= CUT_RATIO * level:
            jumps[i] = change
    return jumps


def find_cuts(frames: np.ndarray, fps: float) -> list[float]:
    """Times of hard cuts, from small gray frames.

    The full picture shows most cuts. While a game camera turns fast it hides them,
    but the calm webcam area still shows an editor punch-in. So each area counts too.
    """
    steps = np.abs(np.diff(frames.astype(np.int16), axis=0))
    jumps = _jumps(steps.mean(axis=(1, 2)), fps, CUT_MIN_CHANGE)
    for rows in np.array_split(steps, CUT_AREAS[0], axis=1):
        for area in np.array_split(rows, CUT_AREAS[1], axis=2):
            jumps = np.maximum(jumps, _jumps(area.mean(axis=(1, 2)), fps, AREA_MIN_CHANGE))
    gap = round(fps * MIN_SHOT_S)
    cuts: list[int] = []
    for i in np.flatnonzero(jumps):
        if not cuts or i - cuts[-1] >= gap:
            cuts.append(int(i))
        elif jumps[i] > jumps[cuts[-1]]:
            cuts[-1] = int(i)
    # A little before the new picture. At 0.5 a 30 fps source would leak one old
    # frame into the new segment after the conversion to 60 fps.
    return [(i + 0.75) / fps for i in cuts]


def load_clip(path: Path) -> Clip:
    width, height, fps, duration = _probe(path)
    small = np.stack(list(_decode(path, fps, *CUT_SIZE, "gray")))
    edges = [0.0, *find_cuts(small, fps), duration]
    shots = [Shot(a, b, []) for a, b in zip(edges, edges[1:]) if b > a]

    sample_h = round(SAMPLE_WIDTH * height / width / 2) * 2
    index = 0
    # The fps filter rounds to the nearest frame: sample i shows the picture near i / SAMPLE_FPS.
    guard = 0.5 / SAMPLE_FPS
    for i, frame in enumerate(_decode(path, SAMPLE_FPS, SAMPLE_WIDTH, sample_h, "bgr24")):
        t = i / SAMPLE_FPS
        while index + 1 < len(shots) and t >= shots[index].end:
            index += 1
        shot = shots[index]
        near_cut = t - shot.start < guard and index > 0 or shot.end - t < guard and index + 1 < len(shots)
        if not near_cut:
            shot.frames.append(frame)
    return Clip(width, height, duration, _absorb_unsampled(shots))


def _absorb_unsampled(shots: list[Shot]) -> list[Shot]:
    kept: list[Shot] = []
    for shot in shots:
        if shot.frames or not kept:
            kept.append(shot)
        else:
            kept[-1].end = shot.end
    if len(kept) > 1 and not kept[0].frames:
        kept[1].start = kept[0].start
        kept.pop(0)
    return kept
