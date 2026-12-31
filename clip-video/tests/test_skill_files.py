from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_skill_and_references_exist_and_name_the_skill():
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert "name: clip-video" in skill
    assert "30" in skill and "75" in skill
    assert (ROOT / "references" / "detection.md").exists()
    assert (ROOT / "references" / "style.md").exists()
    assert (ROOT / "references" / "verification.md").exists()
    detection = (ROOT / "references" / "detection.md").read_text(encoding="utf-8")
    assert "Signals nominate" in detection
    assert "Do not pad" in detection
    assert "Stranger test" in detection
    assert "Readable stakes" in detection
    assert "Would you watch it on someone else's channel" in detection
    assert "Do not flash the ending first" in detection
    style = (ROOT / "references" / "style.md").read_text(encoding="utf-8")
    verification = (ROOT / "references" / "verification.md").read_text(encoding="utf-8")
    assert "every URL" in skill
    assert "one-off look" in skill
    assert "every URL" in style
    assert "gameplay_stack" in style
    assert "irl_fill" in style
    assert "chat_face" in style
    assert "Do not spoil the payoff" in style
    assert "subscribe or follow bumper" in style
    assert "thin black seam" in style
    assert "keep checklist" in skill
    assert "references/style.md" in verification


def test_detection_includes_scoring_and_edge_case_rules():
    detection = (ROOT / "references" / "detection.md").read_text(encoding="utf-8")
    assert "## Scoring and watch order" in detection
    assert "viewer_clip" in detection
    assert "Active silence" in detection or "active play" in detection
    assert "scanner window" in detection.lower()
    assert "transcript alone" in detection.lower()
    assert "result screen" in detection.lower()


def test_style_and_verification_cover_clean_cover_and_wide_crop():
    style = (ROOT / "references" / "style.md").read_text(encoding="utf-8")
    verification = (ROOT / "references" / "verification.md").read_text(encoding="utf-8")
    assert "clean" in style.lower() and "caption" in style.lower()
    assert "result screen" in style.lower() or "scoreboard" in style.lower()
    assert "review.json" in verification
    assert "notes.txt" in verification
