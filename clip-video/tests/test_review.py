import json
from pathlib import Path

from tools.review import replay_signals, clip_signals, write_review_pack, marker_signals


def test_heatmap_peak_becomes_most_replayed(tmp_path):
    path = tmp_path / "replay.json"
    path.write_text(json.dumps({"heatmap": [
        {"start_time": 10, "end_time": 12, "value": 0.2},
        {"start_time": 80, "end_time": 90, "value": 0.95},
    ]}), encoding="utf-8")
    signals = replay_signals(path)
    assert any(s["kind"] == "most_replayed" and abs(s["t"] - 85) < 6 for s in signals)


def test_viewer_clip_timestamp_is_kept(tmp_path):
    path = tmp_path / "clips.json"
    path.write_text(json.dumps([{"t": 44.0, "title": "fail"}]), encoding="utf-8")
    signals = clip_signals(path)
    assert signals == [{"t": 44.0, "kind": "viewer_clip"}]


def test_video_upload_timestamp_is_not_a_viewer_clip(tmp_path):
    path = tmp_path / "clips.json"
    path.write_text(json.dumps({
        "id": "eXBpNRZct2c",
        "title": "xQc Might Actually Be a Game Developer Now...",
        "duration": 3468,
        "timestamp": 1797365249,
        "epoch": 1797796544,
    }), encoding="utf-8")
    assert clip_signals(path) == []


def test_chapter_at_40_becomes_marker_signal():
    signals = marker_signals({
        "chapters": [
            {"start_time": 40, "title": "Play"},
            {"title": "No start"},
        ]
    })
    assert signals == [{"t": 40.0, "kind": "marker"}]


def test_review_pack_covers_before_and_after(tmp_path):
    candidates = [{"start": 70.0, "end": 145.0, "peak": 100.0, "signals": ["audio", "frames"], "score": 2.0}]
    path = write_review_pack(tmp_path, candidates, duration_s=300.0)
    pack = json.loads(path.read_text(encoding="utf-8"))
    item = pack["candidates"][0]
    assert item["review_start"] == 10.0
    assert item["review_end"] == 190.0
    assert "keep" in item
