from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def output_root() -> Path:
    return ROOT / "output"


def work_root() -> Path:
    return ROOT / "work"


def ensure_runtime_dirs() -> None:
    output_root().mkdir(parents=True, exist_ok=True)
    work_root().mkdir(parents=True, exist_ok=True)
