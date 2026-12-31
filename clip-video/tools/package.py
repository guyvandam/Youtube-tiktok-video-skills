import shutil
from pathlib import Path

KEEP_ANALYSIS = (
    "transcript.json",
    "transcript_map.txt",
    "captions.json",
    "candidates.json",
    "notes.txt",
    "run-note.txt",
    "review.json",
    "prefill.json",
)


def write_zero_clip_run(output_dir: Path, reason: str) -> Path:
    analysis = Path(output_dir) / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    note = analysis / "run-note.txt"
    note.write_text(reason.strip() + "\n", encoding="utf-8")
    return note


def write_clip_txt(path: Path, fields: dict) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = (
        f"TikTok caption: {fields['tiktok_caption']}\n"
        f"YouTube title: {fields['youtube_title']}\n"
        f"YouTube description: {fields['youtube_description']}\n"
        f"Hashtags: {fields['hashtags']}\n"
        f"Why this clip: {fields['why']}\n"
    )
    path.write_text(text, encoding="utf-8")
    return path


def publish_analysis(work_dir: Path, output_dir: Path) -> None:
    analysis = Path(output_dir) / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    work_dir = Path(work_dir)
    for name in KEEP_ANALYSIS:
        src = work_dir / name
        if src.exists():
            shutil.copy2(src, analysis / name)


def cleanup_work(work_dir: Path) -> None:
    work_dir = Path(work_dir)
    if work_dir.exists():
        shutil.rmtree(work_dir)
