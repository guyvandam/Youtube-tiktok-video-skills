from urllib.parse import urlparse


class ClipStop(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def classify_url(url: str) -> dict:
    parsed = urlparse(url)
    host = parsed.netloc.lower().replace("www.", "")
    path = parsed.path.lower()
    if host in {"youtube.com", "m.youtube.com", "youtu.be"}:
        if "/live/" in path:
            raise ClipStop("Live links are not supported.")
        return {"platform": "youtube", "kind": "video"}
    if host in {"twitch.tv", "m.twitch.tv"}:
        if "/videos/" in path:
            return {"platform": "twitch", "kind": "vod"}
        raise ClipStop("Live links are not supported.")
    if host == "kick.com":
        if "/videos/" in path:
            return {"platform": "kick", "kind": "vod"}
        raise ClipStop("Live links are not supported.")
    raise ClipStop("Use a finished YouTube, Twitch VOD, or Kick VOD link.")


def reject_metadata(meta: dict) -> None:
    if meta.get("is_live") or str(meta.get("live_status") or "") == "is_live":
        raise ClipStop("Live links are not supported.")
    availability = str(meta.get("availability") or "public").lower()
    if availability in {"private", "premium_only", "subscriber_only", "needs_auth"}:
        raise ClipStop("This video is private or needs a login.")
    blob = " ".join(
        [str(meta.get("title") or "")] + [str(c) for c in (meta.get("categories") or [])]
    ).lower()
    if any(token in blob for token in ("podcast", "sports", "nba", "nfl", "mlb", "soccer")):
        raise ClipStop("Podcasts and sports are out of scope.")
