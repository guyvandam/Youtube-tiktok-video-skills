from PIL import Image

from tools.frames import frame_signals


def save_color(path, color):
    Image.new("RGB", (64, 64), color).save(path)


def test_scene_change_creates_frame_signal(tmp_path):
    paths = []
    for i, color in enumerate([(0, 0, 0), (0, 0, 0), (255, 255, 255)], start=1):
        path = tmp_path / f"frame_{i:06d}.jpg"
        save_color(path, color)
        paths.append(path)
    signals = frame_signals(paths)
    assert any(s["kind"] == "frames" and abs(s["t"] - 2.0) < 0.1 for s in signals)


def test_static_frames_create_no_signal(tmp_path):
    paths = []
    for i in range(1, 4):
        path = tmp_path / f"frame_{i:06d}.jpg"
        save_color(path, (10, 10, 10))
        paths.append(path)
    assert frame_signals(paths) == []
