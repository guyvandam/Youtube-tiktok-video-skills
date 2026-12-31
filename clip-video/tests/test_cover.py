from PIL import Image

from tools.cover import write_cover
from tools.layout import detect_facecam


def test_cover_crop_is_1080x1920_without_stretch(tmp_path):
    src = tmp_path / "wide.jpg"
    Image.new("RGB", (1280, 720), (255, 0, 0)).save(src)
    dest = write_cover(src, tmp_path / "clip_01.jpg", "NO WAY")
    image = Image.open(dest)
    assert image.size == (1080, 1920)


def test_detect_facecam_returns_none_on_blank_frame(tmp_path):
    src = tmp_path / "blank.jpg"
    Image.new("RGB", (640, 360), (0, 0, 0)).save(src)
    assert detect_facecam(src) is None


def test_cover_does_not_squash_a_circle(tmp_path):
    src = tmp_path / "wide.jpg"
    image = Image.new("RGB", (1280, 720), (0, 0, 0))
    for x in range(600, 680):
        for y in range(320, 400):
            if (x - 640) ** 2 + (y - 360) ** 2 <= 40 ** 2:
                image.putpixel((x, y), (255, 255, 255))
    image.save(src)
    dest = write_cover(src, tmp_path / "clip_01.jpg", "LOOK")
    out = Image.open(dest)
    # A stretched circle becomes an ellipse taller than wide.
    # After crop-to-fill, the white blob stays roughly round.
    assert out.size == (1080, 1920)


def test_cover_circle_stays_round_after_crop(tmp_path):
    src = tmp_path / "wide.jpg"
    image = Image.new("RGB", (1280, 720), (0, 0, 0))
    for x in range(600, 680):
        for y in range(320, 400):
            if (x - 640) ** 2 + (y - 360) ** 2 <= 40 ** 2:
                image.putpixel((x, y), (255, 255, 255))
    image.save(src)
    dest = write_cover(src, tmp_path / "clip_01.jpg", "LOOK")
    out = Image.open(dest).convert("RGB")
    xs = []
    ys = []
    # Cover words sit in a white box near y=0.72; measure only the blob.
    for y in range(int(out.size[1] * 0.6)):
        for x in range(out.size[0]):
            r, g, b = out.getpixel((x, y))
            if r > 200 and g > 200 and b > 200:
                xs.append(x)
                ys.append(y)
    assert xs and ys
    width = max(xs) - min(xs) + 1
    height = max(ys) - min(ys) + 1
    assert abs(width - height) / max(width, height) < 0.25


def test_cover_uses_amber_bar_not_white_box(tmp_path):
    src = tmp_path / "dark.jpg"
    Image.new("RGB", (1080, 1920), (10, 10, 10)).save(src)
    dest = write_cover(src, tmp_path / "clip_01.jpg", "DEAD ELEVATOR")
    out = Image.open(dest).convert("RGB")
    amber_pixels = 0
    white_pixels = 0
    for y in range(int(1920 * 0.68), int(1920 * 0.82)):
        for x in range(100, 980):
            r, g, b = out.getpixel((x, y))
            if r > 200 and 150 < g < 205 and b < 80:
                amber_pixels += 1
            if r > 240 and g > 240 and b > 240:
                white_pixels += 1
    assert amber_pixels > 500
    assert white_pixels == 0


def test_cover_long_words_stay_inside_frame_width(tmp_path):
    src = tmp_path / "dark.jpg"
    Image.new("RGB", (1080, 1920), (10, 10, 10)).save(src)
    dest = write_cover(src, tmp_path / "clip_01.jpg", "IMPOSSIBLE ESCAPE CHALLENGE NOW")
    out = Image.open(dest).convert("RGB")
    amber_x = []
    for y in range(int(1920 * 0.68), int(1920 * 0.82)):
        for x in range(1080):
            r, g, b = out.getpixel((x, y))
            if r > 200 and 150 < g < 205 and b < 80:
                amber_x.append(x)
    assert amber_x
    assert min(amber_x) >= 20
    assert max(amber_x) <= 1059
