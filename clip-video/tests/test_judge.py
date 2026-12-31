from tools.judge import prefill_window
from tools.keep_rules import reject_reason


def test_prefill_marks_short_honest_beat():
    candidate = {"start": 10.0, "end": 80.0, "peak": 40.0, "signals": ["audio", "frames"], "score": 2}
    transcript = {"segments": [{"start": 38.0, "end": 42.0, "text": "wow", "words": []}]}
    window = prefill_window(candidate, transcript)
    assert window["honest_beat_s"] < 30
    assert reject_reason(window) == "Honest beat is shorter than 30 seconds. Do not pad."


def test_prefill_detects_slur_and_mute():
    candidate = {"start": 0.0, "end": 70.0, "peak": 20.0, "signals": ["transcript"], "score": 1}
    transcript = {"segments": [{"start": 5.0, "end": 8.0, "text": "", "words": []}]}
    window = prefill_window(candidate, transcript)
    assert window["muted"] is True


def test_prefill_records_speech_gap_without_auto_failing_dead_middle():
    candidate = {"start": 0.0, "end": 68.0, "peak": 30.0, "signals": ["audio", "frames"], "score": 2.0}
    transcript = {
        "segments": [
            {"start": 1.0, "end": 10.0, "text": "go now", "words": []},
            {"start": 28.0, "end": 67.0, "text": "made it", "words": []},
        ]
    }
    window = prefill_window(candidate, transcript)
    assert window["speech_gap_s"] == 18.0
    assert window["dead_middle_s"] == 0.0
    assert reject_reason(window) is None


def test_prefill_preserves_explicit_dead_middle():
    candidate = {
        "start": 0.0,
        "end": 68.0,
        "peak": 30.0,
        "signals": ["audio", "frames"],
        "score": 2.0,
        "dead_middle_s": 12.0,
    }
    transcript = {
        "segments": [
            {"start": 1.0, "end": 10.0, "text": "go now", "words": []},
            {"start": 28.0, "end": 67.0, "text": "made it", "words": []},
        ]
    }
    window = prefill_window(candidate, transcript)
    assert window["speech_gap_s"] == 18.0
    assert window["dead_middle_s"] == 12.0
