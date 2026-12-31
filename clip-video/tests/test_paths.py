from pathlib import Path

from tools.paths import ROOT as TOOLS_ROOT, output_root, work_root, ensure_runtime_dirs

ROOT = Path(__file__).resolve().parents[1]


def test_roots_live_under_clipping_streamers():
    assert TOOLS_ROOT == ROOT
    assert output_root() == ROOT / "output"
    assert work_root() == ROOT / "work"


def test_ensure_runtime_dirs_creates_output_and_work(tmp_path, monkeypatch):
    monkeypatch.setattr("tools.paths.ROOT", tmp_path)
    ensure_runtime_dirs()
    assert (tmp_path / "output").is_dir()
    assert (tmp_path / "work").is_dir()
