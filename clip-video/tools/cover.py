from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tools.copycheck import public_text_has_swear

COVER_WIDTH = 1080
COVER_HEIGHT = 1920
COVER_AMBER = (240, 180, 41)  # #F0B429
COVER_INK = (8, 8, 8)         # #080808


def _scale_to_cover_center_crop(image: Image.Image, width: int, height: int) -> Image.Image:
    src_w, src_h = image.size
    scale = max(width / src_w, height / src_h)
    new_w = max(width, int(round(src_w * scale)))
    new_h = max(height, int(round(src_h * scale)))
    image = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - width) // 2
    top = (new_h - height) // 2
    return image.crop((left, top, left + width, top + height))


def write_cover(frame_path: Path, dest: Path, words: str) -> Path:
    if public_text_has_swear(words):
        raise ValueError("Cover text must stay free of swears.")
    image = Image.open(frame_path).convert("RGB")
    image = _scale_to_cover_center_crop(image, COVER_WIDTH, COVER_HEIGHT)
    draw = ImageDraw.Draw(image)
    text = " ".join(words.split()[:4]).upper()
    font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    font_size = 88
    while font_size >= 48:
        try:
            candidate_font = ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", font_size)
        except Exception:
            try:
                candidate_font = ImageFont.truetype("arial.ttf", max(40, font_size - 12))
            except Exception:
                break
        candidate_box = draw.textbbox((0, 0), text, font=candidate_font)
        font = candidate_font
        bbox = candidate_box
        if (bbox[2] - bbox[0]) <= (COVER_WIDTH - 120):
            break
        font_size -= 4
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (COVER_WIDTH - tw) / 2
    y = COVER_HEIGHT * 0.72
    draw.rectangle((x - 24, y - 16, x + tw + 24, y + th + 20), fill=COVER_AMBER)
    draw.text((x - bbox[0], y - bbox[1]), text, fill=COVER_INK, font=font)
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, format="JPEG", quality=90)
    return dest
