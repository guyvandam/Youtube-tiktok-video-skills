import pytest

from tools.validate import ClipStop, classify_url, reject_metadata


def test_accepts_youtube_twitch_vod_kick_vod():
    assert classify_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")["platform"] == "youtube"
    assert classify_url("https://www.twitch.tv/videos/123456")["kind"] == "vod"
    assert classify_url("https://kick.com/xqc/videos/abc")["platform"] == "kick"


def test_rejects_live_links():
    with pytest.raises(ClipStop, match="Live links are not supported"):
        classify_url("https://www.twitch.tv/xqc")
    with pytest.raises(ClipStop, match="Live links are not supported"):
        classify_url("https://kick.com/xqc")


def test_rejects_unknown_hosts():
    with pytest.raises(ClipStop, match="Use a finished YouTube, Twitch VOD, or Kick VOD link"):
        classify_url("https://example.com/video")


def test_rejects_private_and_podcast_and_sports():
    with pytest.raises(ClipStop, match="This video is private or needs a login"):
        reject_metadata({"availability": "private"})
    with pytest.raises(ClipStop, match="Podcasts and sports are out of scope"):
        reject_metadata({"categories": ["Podcasts"], "title": "Talk"})
    with pytest.raises(ClipStop, match="Podcasts and sports are out of scope"):
        reject_metadata({"categories": ["Sports"], "title": "Match"})
