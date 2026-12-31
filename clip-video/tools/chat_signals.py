import re
from statistics import median

WINDOW_S = 5.0
SPIKE_RATIO = 2.5
MIN_UNIQUE_USERS = 5
NOISE_TOKENS = (
    re.compile(r"\braid\b", re.I),
    re.compile(r"\bgiveaway\b", re.I),
    re.compile(r"sub train", re.I),
    re.compile(r"\blag\b", re.I),
    re.compile(r"\bhello\b", re.I),
    re.compile(r"\bhi\b", re.I),
)


def shift_chat_peak(peak_s: float, lag_s: float = 25.0) -> float:
    return max(0.0, peak_s - lag_s)


def _is_noise_text(text: str) -> bool:
    value = str(text or "")
    return any(pattern.search(value) for pattern in NOISE_TOKENS)


def chat_peaks(events: list[dict]) -> list[dict]:
    if not events:
        return []
    times = [float(event.get("t") or 0.0) for event in events]
    start = min(times)
    end = max(times)
    first_bin = int(start // WINDOW_S)
    last_bin = int(end // WINDOW_S)
    bins: list[list[dict]] = [[] for _ in range(last_bin - first_bin + 1)]
    for event in events:
        index = int(float(event.get("t") or 0.0) // WINDOW_S) - first_bin
        bins[index].append(event)
    counts = [len(bucket) for bucket in bins]
    peaks = []
    for i, bucket in enumerate(bins):
        if not bucket:
            continue
        history = counts[max(0, i - 8):i]
        baseline = float(median(history)) if history else 0.0
        unique_users = {str(event.get("user") or "") for event in bucket}
        noise = sum(1 for event in bucket if _is_noise_text(event.get("text") or ""))
        if (
            counts[i] > SPIKE_RATIO * baseline
            and len(unique_users) >= MIN_UNIQUE_USERS
            and noise <= len(bucket) / 2
        ):
            peak_t = min(float(event.get("t") or 0.0) for event in bucket)
            peaks.append({"t": shift_chat_peak(peak_t), "kind": "chat"})
    return peaks
