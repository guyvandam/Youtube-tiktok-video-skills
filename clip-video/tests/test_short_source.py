from tools.package import write_zero_clip_run


def test_short_source_writes_note_and_no_clips(tmp_path):
    note = write_zero_clip_run(tmp_path / "kai_short", "Source is under 30 seconds.")
    assert note == tmp_path / "kai_short" / "analysis" / "run-note.txt"
    assert "under 30 seconds" in note.read_text(encoding="utf-8")
    assert list((tmp_path / "kai_short").glob("clip_*.mp4")) == []
