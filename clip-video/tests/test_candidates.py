from tools.chat_signals import shift_chat_peak
from tools.candidates import merge_candidates, skim_gaps, resolve_overlap


def test_chat_peak_shifts_earlier():
    assert shift_chat_peak(100.0) == 75.0


def test_merge_keeps_window_with_two_signals():
    signals = [
        {"t": 50.0, "kind": "audio"},
        {"t": 52.0, "kind": "transcript"},
        {"t": 200.0, "kind": "audio"},
    ]
    merged = merge_candidates(signals, duration_s=300.0)
    peaks = [round(c["peak"]) for c in merged]
    assert 51 in peaks
    assert 200 not in peaks


def test_gap_skim_adds_quiet_window():
    candidates = [{"start": 10.0, "end": 80.0, "peak": 40.0, "signals": ["audio", "frames"], "score": 2.0}]
    skimmed = skim_gaps(candidates, duration_s=300.0, gap_s=90.0)
    assert any(c["signals"] == ["gap_skim"] for c in skimmed)


def test_same_moment_keeps_stronger_clip():
    keeps = [
        {"start": 10.0, "end": 80.0, "score": 3.0, "id": "a"},
        {"start": 12.0, "end": 82.0, "score": 5.0, "id": "b"},
    ]
    resolved = resolve_overlap(keeps)
    assert [k["id"] for k in resolved] == ["b"]


def test_weighted_scoring_ranks_reaction_pair_above_audio_frames():
    signals = [
        {"t": 40.0, "kind": "audio"},
        {"t": 42.0, "kind": "frames"},
        {"t": 150.0, "kind": "audio"},
        {"t": 152.0, "kind": "transcript"},
    ]
    merged = merge_candidates(signals, duration_s=300.0)
    assert len(merged) == 2
    assert round(merged[0]["peak"]) == 151
    assert merged[0]["score"] == 4.0
    assert round(merged[1]["peak"]) == 41
    assert merged[1]["score"] == 2.0


def test_strong_voice_spike_nominates_alone_while_plain_audio_does_not():
    signals = [
        {"t": 60.0, "kind": "audio", "strong": True},
        {"t": 200.0, "kind": "audio"},
    ]
    merged = merge_candidates(signals, duration_s=300.0)
    peaks = [round(c["peak"]) for c in merged]
    assert 60 in peaks
    assert 200 not in peaks
    assert merged[0]["score"] == 2.0


def test_audience_plus_reaction_gets_synergy_bonus():
    signals = [
        {"t": 100.0, "kind": "chat"},
        {"t": 102.0, "kind": "audio"},
    ]
    merged = merge_candidates(signals, duration_s=300.0)
    assert len(merged) == 1
    assert merged[0]["score"] == 5.0


def test_skim_gaps_uses_chronological_peaks_and_preserves_watch_order():
    candidates = [
        {"start": 170.0, "end": 245.0, "peak": 200.0, "signals": ["audio", "transcript"], "score": 4.0},
        {"start": 20.0, "end": 95.0, "peak": 50.0, "signals": ["audio", "frames"], "score": 2.0},
        {"start": 200.0, "end": 275.0, "peak": 230.0, "signals": ["chat", "audio"], "score": 5.0},
    ]
    skimmed = skim_gaps(candidates, duration_s=400.0, gap_s=90.0)
    signal_items = [c for c in skimmed if c["signals"] != ["gap_skim"]]
    gap_items = [c for c in skimmed if c["signals"] == ["gap_skim"]]
    assert [(c["score"], c["peak"]) for c in signal_items] == [
        (5.0, 230.0),
        (4.0, 200.0),
        (2.0, 50.0),
    ]
    assert skimmed[:3] == signal_items
    assert skimmed[3:] == gap_items
    assert [c["peak"] for c in gap_items] == [125.0, 315.0]
    assert all(c["score"] == 0.5 for c in gap_items)
