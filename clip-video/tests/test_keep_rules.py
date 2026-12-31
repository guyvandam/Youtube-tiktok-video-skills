from tools.keep_rules import duration_ok, reject_reason, mechanical_keep


def test_duration_must_be_30_to_75():
    assert duration_ok(0.0, 30.0) is True
    assert duration_ok(0.0, 75.0) is True
    assert duration_ok(0.0, 29.9) is False
    assert duration_ok(0.0, 75.1) is False


def test_short_honest_beat_is_rejected_without_padding():
    window = {
        "start": 0.0,
        "end": 45.0,
        "honest_beat_s": 22.0,
        "opens_on_dead": False,
        "dead_middle_s": 0.0,
        "muted": False,
        "slur": False,
        "swear_joke_only": False,
        "needs_history": False,
        "music_only_claimed": False,
    }
    assert reject_reason(window) == "Honest beat is shorter than 30 seconds. Do not pad."
    assert mechanical_keep(window) is False


def test_clean_window_passes_mechanical_checks():
    window = {
        "start": 10.0,
        "end": 80.0,
        "honest_beat_s": 70.0,
        "opens_on_dead": False,
        "dead_middle_s": 2.0,
        "muted": False,
        "slur": False,
        "swear_joke_only": False,
        "needs_history": False,
        "music_only_claimed": False,
    }
    assert reject_reason(window) is None
    assert mechanical_keep(window) is True
