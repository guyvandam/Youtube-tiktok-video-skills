import re

_SWEAR = re.compile(r"\b(fuck\w*|shit\w*|bitch\w*|asshole)\b", re.I)
_EMOJI = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002700-\U000027BF"
    "]+",
    flags=re.UNICODE,
)


def public_text_has_swear(text: str) -> bool:
    return bool(_SWEAR.search(text or ""))


def youtube_title_length(title: str) -> int:
    length = 0
    for char in title:
        length += 2 if _EMOJI.match(char) else 1
    return length


def youtube_title_ok(title: str) -> bool:
    return youtube_title_length(title) <= 100 and not public_text_has_swear(title)


def clip_txt_ok(text: str) -> bool:
    required = (
        "TikTok caption:",
        "YouTube title:",
        "YouTube description:",
        "Hashtags:",
        "Why this clip:",
    )
    return all(label in text for label in required)


_SPAM_TAGS = frozenset({"#viral", "#trending", "#foryoupage", "#explorepage", "#blowthisup"})
_HASHTAG_RE = re.compile(r"#[A-Za-z0-9_]+")


def validate_viral_copy(fields: dict, hook_title: str = "") -> list[str]:
    """Return advisory algorithm-optimization warnings for TikTok/Shorts copy and hook title."""
    warnings: list[str] = []
    if not isinstance(fields, dict):
        return ["Copy fields must be a dictionary."]
    yt_title = str(fields.get("youtube_title") or "").strip()
    if youtube_title_length(yt_title) > 60:
        warnings.append(
            "YouTube title exceeds 60 chars; front-load the hook in the first 40-55 chars to avoid mobile truncation."
        )
    hashtags_raw = str(fields.get("hashtags") or "")
    tags = [t.lower() for t in _HASHTAG_RE.findall(hashtags_raw)]
    if len(tags) < 3 or len(tags) > 6:
        warnings.append(
            f"Found {len(tags)} hashtags; target 3-5 focused categorization tags (streamer + topic/game + niche)."
        )
    spam_found = sorted(set(tags) & _SPAM_TAGS)
    if spam_found:
        warnings.append(
            f"Avoid dead/generic spam hashtags ({', '.join(spam_found)}); use niche topic tags instead."
        )
    yt_desc = str(fields.get("youtube_description") or "")
    if "#shorts" not in yt_desc.lower() and "#shorts" not in tags:
        warnings.append("Include #shorts in YouTube description or hashtags.")
    hook_clean = str(hook_title or "").strip()
    if hook_clean:
        if public_text_has_swear(hook_clean):
            warnings.append("Hook title must stay free of swears.")
        if len(hook_clean) > 95:
            warnings.append(
                "Hook title is over 95 chars; keep on-screen hook banners punchy (6-14 words) so viewers read them in <2s."
            )
    return warnings
