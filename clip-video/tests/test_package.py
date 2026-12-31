from tools.package import write_clip_txt, publish_analysis, cleanup_work


def test_write_clip_txt_contains_required_fields(tmp_path):
    path = write_clip_txt(tmp_path / "clip_01.txt", {
        "tiktok_caption": "Kai Cenat failed the train #kaicenat #gta #fyp",
        "youtube_title": "Kai Cenat Failed The Train Mission",
        "youtube_description": "Kai Cenat Failed The Train Mission\n#shorts #kaicenat",
        "hashtags": "#kaicenat #gta #shorts #fyp",
        "why": "Stranger-readable fail with an honest 68 second beat.",
    })
    text = path.read_text(encoding="utf-8")
    assert "TikTok caption:" in text
    assert "YouTube title:" in text
    assert "Why this clip:" in text


def test_cleanup_keeps_analysis_and_deletes_work(tmp_path):
    work = tmp_path / "work" / "run1"
    output = tmp_path / "output" / "kai"
    work.mkdir(parents=True)
    (work / "proxy.mp4").write_bytes(b"proxy")
    (work / "transcript.json").write_text("{}", encoding="utf-8")
    (work / "candidates.json").write_text("[]", encoding="utf-8")
    (work / "notes.txt").write_text("kept clip 1", encoding="utf-8")
    publish_analysis(work, output)
    cleanup_work(work)
    assert (output / "analysis" / "transcript.json").exists()
    assert (output / "analysis" / "candidates.json").exists()
    assert not work.exists()


def test_publish_analysis_copies_prefill_when_present(tmp_path):
    work = tmp_path / "work"
    output = tmp_path / "out"
    work.mkdir()
    (work / "prefill.json").write_text("[]", encoding="utf-8")
    publish_analysis(work, output)
    assert (output / "analysis" / "prefill.json").exists()
