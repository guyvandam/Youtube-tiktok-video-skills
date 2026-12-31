from tools.captions import mask_caption_swears
from tools.copycheck import youtube_title_ok, public_text_has_swear, clip_txt_ok


def test_caption_masks_strong_swears():
    assert mask_caption_swears("shut the fuck up") == "shut the F*CK up"


def test_youtube_title_limit_counts_emoji_as_two():
    assert youtube_title_ok("Kai Cenat Failed The Train Mission") is True
    assert youtube_title_ok("A" * 101) is False
    assert youtube_title_ok("Kai " + "😭") is True
    assert youtube_title_ok(("A" * 99) + "😭") is False


def test_public_text_rejects_swears():
    assert public_text_has_swear("Kai Cenat fucks up") is True
    assert public_text_has_swear("Kai Cenat Failed The Train") is False


def test_clip_txt_requires_all_fields():
    text = """TikTok caption: Kai Cenat failed the train mission #kaicenat #gta #fyp
YouTube title: Kai Cenat Failed The Train Mission
YouTube description: Kai Cenat Failed The Train Mission
#shorts #kaicenat #gta
Hashtags: #kaicenat #gta #shorts #fyp
Why this clip: A stranger can retell the failed mission, the hook is immediate, and the beat fills 68 seconds.
"""
    assert clip_txt_ok(text) is True
    assert clip_txt_ok("TikTok caption: hi") is False
