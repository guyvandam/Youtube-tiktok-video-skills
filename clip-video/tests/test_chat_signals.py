from tools.chat_signals import chat_peaks


def test_unique_chatter_spike_is_shifted():
    events = []
    for i in range(40):
        events.append({"t": float(i), "user": f"u{i%3}", "text": "hello"})
    for i in range(12):
        events.append({"t": 100.0 + i * 0.1, "user": f"fan{i}", "text": "LUL"})
    peaks = chat_peaks(events)
    assert peaks
    assert all(p["kind"] == "chat" for p in peaks)
    assert any(abs(p["t"] - 75.0) < 6 for p in peaks)


def test_raid_text_is_ignored():
    events = [{"t": 50.0 + i * 0.1, "user": f"r{i}", "text": "raid incoming"} for i in range(20)]
    assert chat_peaks(events) == []
