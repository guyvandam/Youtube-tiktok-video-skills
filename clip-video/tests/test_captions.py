from tools.captions import caption_lines_for_window, mask_caption_swears, write_ass_captions


def test_caption_lines_mask_swears_and_stay_in_window():
    transcript = {
        "segments": [{
            "start": 10.0,
            "end": 12.0,
            "text": "shut the fuck up",
            "words": [
                {"start": 10.0, "end": 10.3, "word": "shut"},
                {"start": 10.3, "end": 10.6, "word": "the"},
                {"start": 10.6, "end": 11.0, "word": "fuck"},
                {"start": 11.0, "end": 11.3, "word": "up"},
            ],
        }]
    }
    lines = caption_lines_for_window(transcript, 10.0, 12.0)
    joined = " ".join(line["text"] for line in lines)
    assert "F*CK" in joined
    assert all(10.0 <= line["start"] <= 12.0 for line in lines)


def test_caption_lines_split_on_speech_gap():
    transcript = {
        "segments": [{
            "start": 1.0,
            "end": 8.0,
            "text": "Oh Like it Oh",
            "words": [
                {"start": 1.0, "end": 1.3, "word": "Oh"},
                {"start": 4.0, "end": 4.3, "word": "Like"},
                {"start": 4.3, "end": 4.6, "word": "it"},
                {"start": 7.5, "end": 7.8, "word": "Oh"},
            ],
        }]
    }
    lines = caption_lines_for_window(transcript, 0.0, 10.0)
    assert [line["text"] for line in lines] == ["Oh", "Like it", "Oh"]
    assert lines[0]["end"] == 1.3
    assert lines[1]["start"] == 4.0
    assert lines[1]["words"][0]["word"] == "Like"


def test_caption_lines_keep_short_spoken_groups():
    transcript = {
        "segments": [{
            "start": 1.0,
            "end": 3.0,
            "text": "There's a ledge drop down to me",
            "words": [
                {"start": 1.0, "end": 1.2, "word": "There's"},
                {"start": 1.2, "end": 1.3, "word": "a"},
                {"start": 1.3, "end": 1.6, "word": "ledge"},
                {"start": 1.6, "end": 1.9, "word": "drop"},
                {"start": 1.9, "end": 2.1, "word": "down"},
                {"start": 2.1, "end": 2.2, "word": "to"},
                {"start": 2.2, "end": 2.5, "word": "me"},
            ],
        }]
    }
    lines = caption_lines_for_window(transcript, 1.0, 3.0)
    assert all(len(line["text"].split()) <= 3 for line in lines)
    assert lines[0]["words"]


def test_ass_captions_use_amber_highlight_bar_and_all_caps(tmp_path):
    dest = write_ass_captions(
        tmp_path / "clip.ass",
        [{
            "start": 0.2,
            "end": 1.0,
            "text": "I can see",
            "words": [
                {"start": 0.2, "end": 0.4, "word": "I"},
                {"start": 0.4, "end": 0.6, "word": "can"},
                {"start": 0.6, "end": 1.0, "word": "see"},
            ],
        }],
        layout="gameplay_stack",
    )
    body = dest.read_text(encoding="utf-8")
    assert "Impact" in body
    assert "I CAN" not in body
    assert "SEE" in body
    assert "&H0029B4F0" in body
    assert "\\p1" in body
    def event_start(line: str) -> str:
        return line.split(",")[1]

    see_line = next(line for line in body.splitlines() if line.endswith("SEE") and "bord0" in line)
    box_line = next(
        line for line in body.splitlines()
        if "\\p1" in line and event_start(line) == event_start(see_line)
    )
    see_x = float(see_line.split("\\pos(")[1].split(",")[0])
    box_x = float(box_line.split("\\pos(")[1].split(",")[0])
    box_w = float(box_line.split(" l ")[1].split(" ")[0])
    assert abs((box_x + box_w / 2.0) - see_x) < 1.0
