import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "tools" / "run.py"


def test_run_help_works_from_repo_root():
    result = subprocess.run(
        [sys.executable, str(RUN), "--help"],
        cwd=str(ROOT.parents[0]),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--stage" in result.stdout


def test_run_help_works_from_skill_root():
    result = subprocess.run(
        [sys.executable, str(RUN), "--help"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def test_run_help_lists_orchestrated_stages():
    result = subprocess.run(
        [sys.executable, str(RUN), "--help"],
        cwd=str(ROOT.parents[0]),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "start" in result.stdout
    assert "finish-keep" in result.stdout
    assert "finish" in result.stdout
    assert "ingest" in result.stdout
    assert "package" in result.stdout


def test_finish_without_kept_count_fails():
    result = subprocess.run(
        [sys.executable, str(RUN), "--url", "https://youtu.be/dQw4w9WgXcQ", "--stage", "finish", "--work", "w", "--output", "o"],
        cwd=str(ROOT.parents[0]),
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "Pass --kept-count." in (result.stderr + result.stdout)
    assert "runtime:" in result.stderr

