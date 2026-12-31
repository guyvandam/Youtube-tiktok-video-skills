MIN_CLIP_S = 30.0
MAX_CLIP_S = 75.0


def duration_ok(start: float, end: float) -> bool:
    length = end - start
    return MIN_CLIP_S <= length <= MAX_CLIP_S


def reject_reason(window: dict) -> str | None:
    if not duration_ok(float(window["start"]), float(window["end"])):
        return "Clip duration must be 30 to 75 seconds."
    if float(window.get("honest_beat_s") or 0) < MIN_CLIP_S:
        return "Honest beat is shorter than 30 seconds. Do not pad."
    if window.get("opens_on_dead"):
        return "Window opens on dead setup."
    if float(window.get("dead_middle_s") or 0) > 10:
        return "Window has more than 10 seconds of dead middle."
    if window.get("muted"):
        return "Window sits in muted audio."
    if window.get("slur"):
        return "Window contains a slur."
    if window.get("swear_joke_only"):
        return "Joke is only the swearing."
    if window.get("needs_history"):
        return "Window needs earlier stream history."
    if window.get("music_only_claimed"):
        return "Window is mostly claimed music."
    return None


def mechanical_keep(window: dict) -> bool:
    return reject_reason(window) is None
