from pathlib import Path
import subprocess

import pytest

from tools.cut import cut_window_with_fallback


def _write_tiny_mp4(dest, with_audio=True):
    dest = Path(dest)
    encoded = dest if dest.suffix.lower() == ".mp4" else dest.with_name(dest.name + ".tmp.mp4")
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "color=c=black:s=320x240:d=1",
    ]
    if with_audio:
        cmd.extend(["-f", "lavfi", "-i", "sine=f=440:d=1", "-shortest", "-c:a", "aac"])
    cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", str(encoded)])
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if encoded != dest:
        dest.write_bytes(encoded.read_bytes())
        encoded.unlink()


class WindowRunner:
    def __init__(self, fail_window=False):
        self.fail_window = fail_window
        self.calls = []

    def __call__(self, args, dest=None):
        self.calls.append(args)
        joined = " ".join(args)
        if self.fail_window and "download-sections" in joined:
            raise RuntimeError("window failed")
        if dest is not None:
            dest = Path(dest)
            if dest.name == "source_high.mp4":
                _write_tiny_mp4(dest)
            else:
                _write_tiny_mp4(dest)
            return dest
        return ""


def test_window_download_writes_dest(tmp_path):
    dest = tmp_path / "win.mp4"
    runner = WindowRunner()
    out = cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=runner)
    assert out.exists()
    assert any("download-sections" in " ".join(c) for c in runner.calls)


def test_failed_window_falls_back_to_full_high_res(tmp_path):
    dest = tmp_path / "win.mp4"
    runner = WindowRunner(fail_window=True)
    out = cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=runner)
    assert out.exists()
    joined = [" ".join(c) for c in runner.calls]
    assert any("download-sections" in c for c in joined)
    assert any("1080" in c or "bestvideo" in c for c in joined)


class FailAll:
    def __call__(self, args, dest=None):
        raise RuntimeError("nope")


def test_failed_fallback_does_not_write_fake_video(tmp_path):
    dest = tmp_path / "win.mp4"
    with pytest.raises(RuntimeError, match="High-res window cut failed"):
        cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=FailAll())
    assert not dest.exists()


def test_window_without_audio_falls_back_to_full_high_res(tmp_path):
    dest = tmp_path / "win.mp4"

    class SilentWindowRunner:
        def __init__(self):
            self.calls = []

        def __call__(self, args, dest=None):
            self.calls.append(args)
            path = Path(dest)
            if path.name == "source_high.mp4":
                subprocess.check_call(
                    [
                        "ffmpeg", "-y",
                        "-f", "lavfi", "-i", "color=c=black:s=320x240:d=2",
                        "-f", "lavfi", "-i", "sine=f=440:d=2",
                        "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        str(path),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                _write_tiny_mp4(path, with_audio=False)
            return path

    runner = SilentWindowRunner()
    out = cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=runner)
    assert out.exists()
    joined = [" ".join(c) for c in runner.calls]
    assert any("download-sections" in c for c in joined)
    assert any("source_high.mp4" in c or "bestvideo" in c for c in joined)


def test_window_download_normalizes_ytdlp_sidecar(tmp_path):
    dest = tmp_path / "win.mp4"

    class SidecarRunner:
        def __call__(self, args, dest=None):
            path = Path(dest)
            written = path.with_suffix(path.suffix + ".webm")
            _write_tiny_mp4(written)
            return written

    out = cut_window_with_fallback(
        "https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=SidecarRunner()
    )
    assert dest.exists()
    assert dest.stat().st_size >= 1000
    assert Path(out) == dest


def test_ytdlp_cookies_env_injected_into_cut_window(tmp_path, monkeypatch):
    cookies = tmp_path / "cut_cookies.txt"
    cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    monkeypatch.setenv("YTDLP_COOKIES", str(cookies))

    dest = tmp_path / "win.mp4"
    runner = WindowRunner()
    cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=runner)
    assert "--cookies" in runner.calls[0]
    assert runner.calls[0][runner.calls[0].index("--cookies") + 1] == str(cookies)


def test_cut_window_propagates_clipstop(tmp_path):
    from tools.validate import ClipStop

    dest = tmp_path / "win.mp4"

    def stop_runner(args, dest=None):
        raise ClipStop("YouTube requires sign-in cookies for this video.")

    with pytest.raises(ClipStop, match="YouTube requires sign-in cookies"):
        cut_window_with_fallback("https://youtu.be/dQw4w9WgXcQ", 0, 1, dest, tmp_path, runner=stop_runner)
