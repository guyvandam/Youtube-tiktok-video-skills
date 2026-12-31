from pathlib import Path
import subprocess
import sys
import tempfile

import cv2
import numpy as np

FACE_CASCADES = (
    "haarcascade_frontalface_default.xml",
    "haarcascade_frontalface_alt2.xml",
    "haarcascade_profileface.xml",
)
YUNET_MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "face_detection_yunet_2023mar.onnx"
_YUNET_DETECTOR = None
_YUNET_LOAD_FAILED = False
OVERLAY_MIN_FACE = 0.024
OVERLAY_MIN_FACE_W = 0.024
OVERLAY_MIN_FACE_H = 0.042
OVERLAY_MAX_FACE = 0.28
OVERLAY_MAX_BOX_W = 0.42
OVERLAY_MAX_BOX_H = 0.42
ZOOM_MAX_BOX_W = 0.68
ZOOM_MAX_BOX_H = 0.72


def choose_layout(source_type: str, has_facecam: bool) -> str:
    source_type = (source_type or "").lower()
    if source_type == "irl":
        return "irl_fill"
    if source_type == "just_chatting":
        return "chat_face"
    if has_facecam:
        return "gameplay_stack"
    if source_type == "gaming":
        return "gameplay_crop"
    return "edited_fill"


def _get_yunet_detector():
    global _YUNET_DETECTOR, _YUNET_LOAD_FAILED
    if _YUNET_DETECTOR is not None:
        return _YUNET_DETECTOR
    if _YUNET_LOAD_FAILED:
        return None
    if not hasattr(cv2, "FaceDetectorYN") or not YUNET_MODEL_PATH.exists():
        _YUNET_LOAD_FAILED = True
        return None
    try:
        _YUNET_DETECTOR = cv2.FaceDetectorYN.create(
            str(YUNET_MODEL_PATH),
            "",
            (320, 320),
            0.52,
            0.3,
            20,
        )
        return _YUNET_DETECTOR
    except Exception:
        _YUNET_LOAD_FAILED = True
        return None


def detect_faces_yunet(
    image: np.ndarray,
    score_threshold: float = 0.52,
) -> list[dict]:
    """Detect faces + 5 facial landmarks using bundled OpenCV YuNet ONNX."""
    if image is None or getattr(image, "size", 0) == 0:
        return []
    detector = _get_yunet_detector()
    if detector is None:
        return []
    h, w = image.shape[:2]
    if w < 24 or h < 24:
        return []
    try:
        detector.setInputSize((int(w), int(h)))
        _, rows = detector.detect(image)
    except Exception:
        return []
    if rows is None or len(rows) == 0:
        return []
    found: list[dict] = []
    for row in rows:
        score = float(row[14]) if len(row) >= 15 else 1.0
        if score < score_threshold:
            continue
        fx = max(0, int(round(float(row[0]))))
        fy = max(0, int(round(float(row[1]))))
        fw = max(1, int(round(float(row[2]))))
        fh = max(1, int(round(float(row[3]))))
        if fw < 10 or fh < 10:
            continue
        fx = min(fx, max(0, w - 1))
        fy = min(fy, max(0, h - 1))
        fw = min(fw, w - fx)
        fh = min(fh, h - fy)
        # Landmarks: right eye (4,5), left eye (6,7), nose (8,9)
        if len(row) >= 10:
            eye_cx = (float(row[4]) + float(row[6])) / 2.0
            eye_cy = (float(row[5]) + float(row[7])) / 2.0
            # Anchor horizontal on eye/box blend and vertical at chin-safe fy + 0.56*fh
            cx = max(float(fx), min(float(fx + fw), 0.65 * eye_cx + 0.35 * (fx + fw / 2.0)))
            cy = max(float(fy), min(float(fy + fh), float(fy) + float(fh) * 0.56))
        else:
            cx = fx + fw / 2.0
            cy = fy + fh * 0.56
        found.append({
            "x": fx,
            "y": fy,
            "w": fw,
            "h": fh,
            "score": score,
            "cx": cx,
            "cy": cy,
        })
    return found


def _iou(a: dict, b: dict) -> float:
    ax1, ay1, ax2, ay2 = a["x"], a["y"], a["x"] + a["w"], a["y"] + a["h"]
    bx1, by1, bx2, by2 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    if inter <= 0:
        return 0.0
    union = a["w"] * a["h"] + b["w"] * b["h"] - inter
    return float(inter) / float(max(1, union))


def _cascade(name: str):
    if not hasattr(cv2, "CascadeClassifier"):
        return None
    return cv2.CascadeClassifier(str(Path(cv2.data.haarcascades) / name))


def _detect_faces(
    gray,
    min_size: int = 24,
    scale_factor: float = 1.08,
    min_neighbors: int = 4,
) -> list[tuple[int, int, int, int]]:
    found = []
    for name in FACE_CASCADES:
        cascade = _cascade(name)
        if cascade is None or cascade.empty():
            continue
        faces = cascade.detectMultiScale(
            gray,
            scaleFactor=scale_factor,
            minNeighbors=min_neighbors,
            minSize=(min_size, min_size),
        )
        if faces is None:
            continue
        for box in faces:
            found.append(tuple(int(v) for v in box))
        if "profile" in name:
            flipped = cv2.flip(gray, 1)
            faces = cascade.detectMultiScale(
                flipped,
                scaleFactor=scale_factor,
                minNeighbors=min_neighbors,
                minSize=(min_size, min_size),
            )
            if faces is None:
                continue
            width = gray.shape[1]
            for x, y, w, h in faces:
                found.append((int(width - x - w), int(y), int(w), int(h)))
    return found


def _corner_rois(width: int, height: int) -> list[tuple[int, int, int, int]]:
    side_w = max(32, int(width * 0.34))
    side_h = max(32, int(height * 0.48))
    return [
        (0, 0, side_w, side_h),
        (width - side_w, 0, side_w, side_h),
        (0, height - side_h, side_w, side_h),
        (width - side_w, height - side_h, side_w, side_h),
    ]


def _collect_faces_detailed(image: np.ndarray) -> list[dict]:
    """Detect faces using YuNet (full frame + corner ROIs) with automatic Haar fallback."""
    if image is None or getattr(image, "size", 0) == 0:
        return []
    height, width = image.shape[:2]
    detailed: list[dict] = []
    if _get_yunet_detector() is not None:
        detailed.extend(detect_faces_yunet(image, score_threshold=0.52))
        for x0, y0, rw, rh in _corner_rois(width, height):
            roi = image[y0 : y0 + rh, x0 : x0 + rw]
            if roi.size == 0:
                continue
            for det in detect_faces_yunet(roi, score_threshold=0.50):
                shifted = {
                    "x": det["x"] + x0,
                    "y": det["y"] + y0,
                    "w": det["w"],
                    "h": det["h"],
                    "score": det["score"],
                    "cx": det["cx"] + x0,
                    "cy": det["cy"] + y0,
                }
                if not any(_iou(shifted, existing) > 0.4 for existing in detailed):
                    detailed.append(shifted)
        if detailed:
            return detailed

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    raw = _detect_faces(gray, min_size=max(24, int(min(width, height) * 0.03)))
    for x0, y0, rw, rh in _corner_rois(width, height):
        roi = gray[y0 : y0 + rh, x0 : x0 + rw]
        if roi.size == 0:
            continue
        for x, y, w, h in _detect_faces(
            roi, min_size=20, scale_factor=1.05, min_neighbors=3
        ):
            raw.append((x + x0, y + y0, w, h))
    for x, y, w, h in raw:
        detailed.append({
            "x": x,
            "y": y,
            "w": w,
            "h": h,
            "score": 0.5,
            "cx": x + w / 2.0,
            "cy": y + h * 0.56,
        })
    return detailed


def _collect_faces(image) -> list[tuple[int, int, int, int]]:
    return [
        (int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"]))
        for d in _collect_faces_detailed(image)
    ]


def _norm_box(x, y, w, h, width, height) -> dict:
    return {
        "x": float(x) / width,
        "y": float(y) / height,
        "w": float(w) / width,
        "h": float(h) / height,
    }


def detect_facecam(frame_path: Path) -> dict | None:
    image = cv2.imread(str(frame_path))
    if image is None:
        return None
    height, width = image.shape[:2]
    if width <= 0 or height <= 0:
        return None
    faces = _collect_faces(image)
    if not faces:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = _detect_faces(gray)
    if not faces:
        return None
    x, y, w, h = max(faces, key=lambda box: int(box[2]) * int(box[3]))
    return _norm_box(x, y, w, h, width, height)


def _face_center(face: dict) -> tuple[float, float]:
    return face["x"] + face["w"] / 2.0, face["y"] + face["h"] / 2.0


OVERLAY_REGIONS = ("TL", "TR", "BL", "BR", "ML", "MR", "TC", "BC")


def classify_face_region(face: dict) -> str:
    """Classify a normalized face box into corner/edge webcam quadrant, fullscreen, or interior."""
    if not face:
        return "interior"
    x = float(face.get("x") or 0.0)
    y = float(face.get("y") or 0.0)
    w = float(face.get("w") or 0.0)
    h = float(face.get("h") or 0.0)
    cx = x + w / 2.0
    cy = y + h / 2.0

    # Large centered face = fullscreen cam
    if (w >= 0.26 or h >= 0.40) and 0.24 <= cx <= 0.76:
        return "fullscreen"
    if (w >= 0.22 or h >= 0.35) and 0.28 <= cx <= 0.72 and 0.20 <= cy <= 0.80:
        return "fullscreen"

    # Four corner quadrants (expanded to eliminate zoomed-corner dead zone)
    if cx <= 0.42 and cy <= 0.46:
        return "TL"
    if cx >= 0.58 and cy <= 0.46:
        return "TR"
    if cx <= 0.42 and cy >= 0.54:
        return "BL"
    if cx >= 0.58 and cy >= 0.54:
        return "BR"

    # Edge-anchored middle webcams
    if cx <= 0.28 and 0.46 < cy < 0.54:
        return "ML"
    if cx >= 0.72 and 0.46 < cy < 0.54:
        return "MR"
    if 0.42 < cx < 0.58 and cy <= 0.20 and y <= 0.10 and w >= 0.045:
        return "TC"
    if 0.42 < cx < 0.58 and cy >= 0.80 and (y + h) >= 0.90 and w >= 0.045:
        return "BC"

    return "interior"


def is_overlay_face(face: dict) -> bool:
    if not face:
        return False
    w = float(face.get("w") or 0.0)
    h = float(face.get("h") or 0.0)
    if w < OVERLAY_MIN_FACE_W or h < OVERLAY_MIN_FACE_H:
        return False
    if w > OVERLAY_MAX_FACE or h > OVERLAY_MAX_FACE * 1.45:
        return False
    score = face.get("score")
    if score is not None and w < 0.04 and float(score) < 0.55:
        return False
    return classify_face_region(face) in OVERLAY_REGIONS


def expand_overlay_box(face: dict, min_w: float = 0.24, min_h: float = 0.22) -> dict:
    x = float(face["x"])
    y = float(face["y"])
    w = float(face["w"])
    h = float(face["h"])
    pad_x = w * 0.78
    pad_top = h * 0.38
    pad_bot = h * 0.34
    x1 = x - pad_x
    y1 = y - pad_top
    x2 = x + w + pad_x
    y2 = y + h + pad_bot
    if x1 <= 0.08:
        x1 = 0.0
    if y1 <= 0.08:
        y1 = 0.0
    if x2 >= 0.92:
        x2 = 1.0
    if y2 >= 0.92:
        y2 = 1.0
    x1 = max(0.0, x1)
    y1 = max(0.0, y1)
    x2 = min(1.0, x2)
    y2 = min(1.0, y2)
    box_w = min(OVERLAY_MAX_BOX_W, max(float(min_w), x2 - x1))
    box_h = min(OVERLAY_MAX_BOX_H, max(float(min_h), y2 - y1))
    if x1 + box_w > 1.0:
        x1 = max(0.0, 1.0 - box_w)
    if y1 + box_h > 1.0:
        y1 = max(0.0, 1.0 - box_h)
    if float(face["x"]) <= 0.20:
        x1 = 0.0
    if float(face["y"]) <= 0.20:
        y1 = 0.0
    if float(face["x"]) + float(face["w"]) >= 0.80:
        x1 = max(0.0, 1.0 - box_w)
    if float(face["y"]) + float(face["h"]) >= 0.80:
        y1 = max(0.0, 1.0 - box_h)
    return {"x": x1, "y": y1, "w": box_w, "h": box_h}


def detect_overlay_facecam(frame_path: Path) -> dict | None:
    image = cv2.imread(str(frame_path))
    if image is None:
        return None
    height, width = image.shape[:2]
    if width <= 0 or height <= 0:
        return None
    candidates = []
    for x, y, w, h in _collect_faces(image):
        face = _norm_box(x, y, w, h, width, height)
        if is_overlay_face(face):
            candidates.append(face)
    if not candidates:
        return None
    face = max(candidates, key=lambda item: item["w"] * item["h"])
    overlay = expand_overlay_box(face)
    if overlay["w"] > OVERLAY_MAX_BOX_W + 0.02 or overlay["h"] > OVERLAY_MAX_BOX_H + 0.02:
        return None
    return overlay


def _median_box(boxes: list[dict]) -> dict:
    def mid(key):
        values = sorted(float(box[key]) for box in boxes)
        return values[len(values) // 2]

    return {"x": mid("x"), "y": mid("y"), "w": mid("w"), "h": mid("h")}


def detect_overlay_from_video(video_path: Path, samples: int = 9) -> dict | None:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        return None
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0) or 30.0
    duration = frame_count / fps if frame_count > 0 else 0.0
    stamps = []
    if duration > 0:
        for index in range(max(1, samples)):
            stamps.append(duration * (index + 0.5) / max(1, samples))
    else:
        stamps = [0.0]
    boxes = []
    tmp = Path(video_path).with_name(Path(video_path).stem + "_overlay_probe.jpg")
    try:
        for stamp in stamps:
            capture.set(cv2.CAP_PROP_POS_MSEC, max(0.0, stamp) * 1000.0)
            ok, frame = capture.read()
            if not ok or frame is None:
                continue
            cv2.imwrite(str(tmp), frame)
            box = detect_overlay_facecam(tmp)
            if box:
                boxes.append(box)
    finally:
        capture.release()
        if tmp.exists():
            tmp.unlink()
    if not boxes:
        return None
    return _median_box(boxes)


def trim_overlay_box(image, overlay: dict | None) -> dict | None:
    if image is None or not overlay:
        return overlay
    height, width = image.shape[:2]
    if width < 8 or height < 8:
        return overlay
    x = int(round(float(overlay["x"]) * width))
    y = int(round(float(overlay["y"]) * height))
    w = int(round(float(overlay["w"]) * width))
    h = int(round(float(overlay["h"]) * height))
    x = max(0, min(x, width - 2))
    y = max(0, min(y, height - 2))
    w = max(2, min(w, width - x))
    h = max(2, min(h, height - y))
    roi = image[y : y + h, x : x + w]
    if roi.size == 0:
        return overlay
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    col = np.mean(np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)), axis=0)
    row = np.mean(np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)), axis=1)
    left, top, right, bottom = 0, 0, w, h
    cx = float(overlay["x"]) + float(overlay["w"]) / 2.0
    cy = float(overlay["y"]) + float(overlay["h"]) / 2.0
    if cx <= 0.40 and w > 16:
        search = range(max(8, int(w * 0.62)), max(9, w - 4))
        if search:
            edge = max(search, key=lambda index: float(col[index]))
            if float(col[edge]) >= 40.0 and edge < w - 6:
                right = edge
    elif cx >= 0.60 and w > 16:
        search = range(4, min(w - 8, max(5, int(w * 0.38))))
        if search:
            edge = max(search, key=lambda index: float(col[index]))
            if float(col[edge]) >= 40.0 and edge > 6:
                left = edge
    if cy <= 0.42 and h > 16:
        bot_start = int(h * 0.50) if float(overlay["h"]) > 0.35 else int(h * 0.88)
        search = range(max(8, bot_start), max(9, h - 4))
        if search:
            edge = max(search, key=lambda index: float(row[index]))
            if float(row[edge]) >= 40.0 and edge < h - 6:
                bottom = edge
    elif cy >= 0.58 and h > 16:
        top_end = int(h * 0.50) if float(overlay["h"]) > 0.35 else int(h * 0.12)
        search = range(4, min(h - 8, max(5, top_end)))
        if search:
            edge = max(search, key=lambda index: float(row[index]))
            if float(row[edge]) >= 40.0 and edge > 6:
                top = edge
    trim_w = max(2, right - left)
    trim_h = max(2, bottom - top)
    min_h_ratio = 0.55 if float(overlay["h"]) > 0.35 else 0.70
    if trim_w < int(w * 0.68) or trim_h < int(h * min_h_ratio):
        return overlay
    return {
        "x": float(x + left) / width,
        "y": float(y + top) / height,
        "w": float(trim_w) / width,
        "h": float(trim_h) / height,
    }


def chat_box_readable(frame_path: Path) -> bool:
    image = cv2.imread(str(frame_path))
    if image is None:
        return False
    height, width = image.shape[:2]
    if width < 8 or height < 8:
        return False
    strip_w = max(1, int(width * 0.18))
    strips = (image[:, :strip_w], image[:, width - strip_w :])
    for strip in strips:
        gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
        if float(gray.std()) < 25:
            continue
        edges = cv2.Canny(gray, 50, 150)
        if float(edges.mean()) / 255.0 >= 0.02:
            return True
    return False


def _vertical_edge_profile(gray: np.ndarray, y0: int, y1: int) -> np.ndarray:
    band = gray[max(0, y0) : max(y0 + 1, y1), :]
    if band.size == 0:
        return np.zeros((gray.shape[1],), dtype=np.float32)
    return np.mean(np.abs(cv2.Sobel(band, cv2.CV_32F, 1, 0, ksize=3)), axis=0)


def _horizontal_edge_profile(gray: np.ndarray, x0: int, x1: int) -> np.ndarray:
    band = gray[:, max(0, x0) : max(x0 + 1, x1)]
    if band.size == 0:
        return np.zeros((gray.shape[0],), dtype=np.float32)
    return np.mean(np.abs(cv2.Sobel(band, cv2.CV_32F, 0, 1, ksize=3)), axis=1)


def _downscale_for_detect(frame: np.ndarray, max_w: int = 640) -> np.ndarray:
    h, w = frame.shape[:2]
    if w <= max_w:
        return frame
    scale = max_w / float(w)
    new_h = max(32, int(round(h * scale)))
    return cv2.resize(frame, (max_w, new_h), interpolation=cv2.INTER_AREA)


def detect_zoom_facecam_box(
    frame,
    base_overlay: dict | None,
    yunet_faces: list[dict] | None = None,
    base_face: dict | None = None,
) -> dict | None:
    """Multi-signal detector for editor punch-in zooms that expand/shift the corner facecam.

    Combines (a) YuNet face scale >= 1.28x / bbox overflow past ``base_overlay``,
    (b) base-border strength vs. shifted outer border peaks, and (c) outward
    aspect-consistent rectangle search (+/-30%). Returns the expanded normalized
    box ``{x, y, w, h}`` or ``None`` if the frame matches ``base_overlay``.
    """
    if frame is None or not base_overlay:
        return None
    if frame.shape[1] < 32 or frame.shape[0] < 32:
        return None

    orig_h, orig_w = frame.shape[:2]
    small = _downscale_for_detect(frame, max_w=640)
    height, width = small.shape[:2]

    bx = float(base_overlay["x"])
    by = float(base_overlay["y"])
    bw = float(base_overlay["w"])
    bh = float(base_overlay["h"])
    bcx = bx + bw / 2.0
    bcy = by + bh / 2.0
    is_left = bcx <= 0.45
    is_right = bcx >= 0.55
    is_top = bcy <= 0.42
    is_bottom = bcy >= 0.58

    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    # 1. Measure base border strength and search outward for shifted borders
    base_strength = 0.0
    base_h_strength = 0.0
    best_zoom_x: int | None = None
    best_zoom_v = 0.0
    if is_left or is_right:
        base_y0 = max(0, int(round(by * height)))
        base_y1 = min(height, max(base_y0 + 8, int(round((by + bh) * height))))
        base_vprof = _vertical_edge_profile(gray, base_y0, base_y1)
        base_edge_x = int(round((bx + bw) * width)) if is_left else int(round(bx * width))
        tol = max(6, int(round(0.025 * width)))
        lo_base = max(0, base_edge_x - tol)
        hi_base = min(width, base_edge_x + tol + 1)
        base_strength = float(np.max(base_vprof[lo_base:hi_base])) if hi_base > lo_base else 0.0

        base_x0 = max(0, int(round(bx * width)))
        base_x1 = min(width, max(base_x0 + 8, int(round((bx + bw) * width))))
        base_hprof = _horizontal_edge_profile(gray, base_x0, base_x1)
        base_edge_y = int(round((by + bh) * height)) if is_top else int(round(by * height))
        ytol = max(6, int(round(0.025 * height)))
        lo_hbase = max(0, base_edge_y - ytol)
        hi_hbase = min(height, base_edge_y + ytol + 1)
        base_h_strength = float(np.max(base_hprof[lo_hbase:hi_hbase])) if hi_hbase > lo_hbase else 0.0

        if is_top:
            band_y0, band_y1 = 0, int(height * 0.60)
        elif is_bottom:
            band_y0, band_y1 = int(height * 0.40), height
        else:
            band_y0, band_y1 = int(height * 0.15), int(height * 0.85)
        vprof = _vertical_edge_profile(gray, band_y0, band_y1)

        if is_left:
            s_lo = min(width - 6, int((bx + bw + 0.06) * width))
            s_hi = min(width - 6, int(ZOOM_MAX_BOX_W * width))
        else:
            s_lo = max(6, int((1.0 - ZOOM_MAX_BOX_W) * width))
            s_hi = max(s_lo + 1, int((bx - 0.06) * width))
        if s_hi > s_lo + 6:
            best_zoom_x = int(s_lo + np.argmax(vprof[s_lo:s_hi]))
            best_zoom_v = float(vprof[best_zoom_x])

    # 2. Signal A: YuNet face scale (>= 1.28x) or bbox overflow past base_overlay
    #    (Never short-circuited by base_strength so interior picture frames/walls cannot block zoom!)
    norm_faces: list[dict] = []
    if yunet_faces is not None:
        for det in yunet_faces:
            # Accept either already-normalized [0..1] boxes or pixel boxes in frame/small coords
            dx = float(det.get("x") or 0.0)
            dy = float(det.get("y") or 0.0)
            dw = float(det.get("w") or 0.0)
            dh = float(det.get("h") or 0.0)
            if dw > 1.0 or dh > 1.0 or dx > 1.0 or dy > 1.0:
                ref_w = float(orig_w) if (dx + dw > width + 2 or dy + dh > height + 2) else float(width)
                ref_h = float(orig_h) if (dx + dw > width + 2 or dy + dh > height + 2) else float(height)
                dx, dy, dw, dh = dx / ref_w, dy / ref_h, dw / ref_w, dh / ref_h
            norm_faces.append({"x": dx, "y": dy, "w": dw, "h": dh, "score": float(det.get("score") or 0.8)})
    else:
        dets = detect_faces_yunet(small, score_threshold=0.50)
        if not dets and _get_yunet_detector() is None:
            # Automatic Haar fallback only if YuNet ONNX is unavailable
            for fx, fy, fw, fh in _detect_faces(
                gray, min_size=max(20, int(min(width, height) * 0.05)), scale_factor=1.06, min_neighbors=3
            ):
                dets.append({"x": fx, "y": fy, "w": fw, "h": fh, "score": 0.55})
        for det in dets:
            norm_faces.append({
                "x": float(det["x"]) / width,
                "y": float(det["y"]) / height,
                "w": float(det["w"]) / width,
                "h": float(det["h"]) / height,
                "score": float(det.get("score") or 0.55),
            })

    # Partition detected faces in the quadrant's expanded search area
    quad_faces: list[dict] = []
    normal_inside_base = False
    for nf in norm_faces:
        nfx, nfy, nfw, nfh = nf["x"], nf["y"], nf["w"], nf["h"]
        ncx, ncy = nfx + nfw / 2.0, nfy + nfh / 2.0
        in_quad_search = (
            (not is_left or ncx <= ZOOM_MAX_BOX_W)
            and (not is_right or ncx >= 1.0 - ZOOM_MAX_BOX_W)
            and (not is_top or ncy <= ZOOM_MAX_BOX_H)
            and (not is_bottom or ncy >= 1.0 - ZOOM_MAX_BOX_H)
        )
        if not in_quad_search:
            continue
        quad_faces.append(nf)
        scaled_up = (
            (base_face is not None and (nfw >= float(base_face["w"]) * 1.28 or nfh >= float(base_face["h"]) * 1.28))
            or (base_face is None and (nfw >= bw * 0.62 or nfh >= bh * 0.78))
        )
        inside_base = (
            nfx >= bx - 0.02
            and nfx + nfw <= bx + bw + 0.02
            and nfy >= by - 0.02
            and nfy + nfh <= by + bh + 0.02
        )
        if inside_base and not scaled_up:
            normal_inside_base = True

    if quad_faces and not normal_inside_base:
        best_f = max(quad_faces, key=lambda item: item["w"] * item["h"])
        nfx, nfy, nfw, nfh = best_f["x"], best_f["y"], best_f["w"], best_f["h"]
        scaled_up = (
            (base_face is not None and (nfw >= float(base_face["w"]) * 1.28 or nfh >= float(base_face["h"]) * 1.28))
            or (base_face is None and (nfw >= bw * 0.62 or nfh >= bh * 0.78))
        )
        overflow_base = (
            (is_left and (nfx + nfw > bx + bw + 0.025))
            or (is_right and (nfx < bx - 0.025))
            or (is_top and (nfy + nfh > by + bh + 0.03))
            or (is_bottom and (nfy < by - 0.03))
            or ((not is_top and not is_bottom) and (nfy < by - 0.03 or nfy + nfh > by + bh + 0.03))
        )
        if (scaled_up or overflow_base) and nfw >= 0.055 and nfh >= 0.095:
            # Compute aspect-consistent zoomed box enclosing the zoomed face
            face_scale = (
                max(nfw / max(float(base_face["w"]), 0.02), nfh / max(float(base_face["h"]), 0.02))
                if base_face
                else max(1.30, (nfx + nfw) / max(bx + bw, 0.08) if is_left else (1.0 - nfx) / max(bw, 0.08))
            )
            face_scale = max(1.25, min(2.6, face_scale))
            if is_left:
                zx = 0.0
                min_zw = min(ZOOM_MAX_BOX_W, max(bw * 1.25, nfx + nfw + nfw * 0.35))
                est_zw = min(ZOOM_MAX_BOX_W, max(min_zw, bw * face_scale))
                # Search vertical border strictly outside the zoomed face
                s_lo_f = min(width - 6, int(round(max(bx + bw + 0.05, nfx + nfw + nfw * 0.10) * width)))
                s_hi_f = min(width - 6, int(round(min(ZOOM_MAX_BOX_W, est_zw * 1.30) * width)))
                zw = est_zw
                if s_hi_f > s_lo_f + 4:
                    vp_f = _vertical_edge_profile(gray, 0 if is_top else int(height * 0.30), int(height * 0.70) if is_top else height)
                    cand_x = int(s_lo_f + np.argmax(vp_f[s_lo_f:s_hi_f]))
                    if float(vp_f[cand_x]) >= 26.0:
                        zw = max(min_zw, min(ZOOM_MAX_BOX_W, float(cand_x) / width))
            elif is_right:
                min_zw = min(ZOOM_MAX_BOX_W, max(bw * 1.25, (1.0 - nfx) + nfw * 0.35))
                est_zw = min(ZOOM_MAX_BOX_W, max(min_zw, bw * face_scale))
                s_lo_f = max(6, int(round(max(1.0 - ZOOM_MAX_BOX_W, 1.0 - est_zw * 1.30) * width)))
                s_hi_f = max(s_lo_f + 1, int(round(min(bx - 0.05, nfx - nfw * 0.10) * width)))
                zw = est_zw
                if s_hi_f > s_lo_f + 4:
                    vp_f = _vertical_edge_profile(gray, 0 if is_top else int(height * 0.30), int(height * 0.70) if is_top else height)
                    cand_x = int(s_lo_f + np.argmax(vp_f[s_lo_f:s_hi_f]))
                    if float(vp_f[cand_x]) >= 26.0:
                        zw = max(min_zw, min(ZOOM_MAX_BOX_W, 1.0 - float(cand_x) / width))
                zx = max(0.0, 1.0 - zw)
            else:
                zw = min(ZOOM_MAX_BOX_W, max(bw * 1.25, nfw * 2.2))
                zx = max(0.0, min(1.0 - zw, (nfx + nfw / 2.0) - zw / 2.0))

            scale_ratio = zw / max(bw, 0.05)
            expected_zh = min(ZOOM_MAX_BOX_H, max(bh * 1.22, bh * scale_ratio))
            h_prof = _horizontal_edge_profile(gray, int(zx * width), int((zx + zw) * width))
            if is_top:
                zy = 0.0
                min_zh = min(ZOOM_MAX_BOX_H, max(bh * 1.20, nfy + nfh + nfh * 0.22))
                hs_lo = min(height - 6, int(round(max(min_zh, expected_zh * 0.70) * height)))
                hs_hi = min(height - 6, int(round(min(ZOOM_MAX_BOX_H, expected_zh * 1.30) * height)))
                zh = max(min_zh, expected_zh)
                if hs_hi > hs_lo + 4:
                    best_y = int(hs_lo + np.argmax(h_prof[hs_lo:hs_hi]))
                    if float(h_prof[best_y]) >= 26.0:
                        zh = max(min_zh, min(ZOOM_MAX_BOX_H, float(best_y) / height))
            elif is_bottom:
                min_zh = min(ZOOM_MAX_BOX_H, max(bh * 1.20, (1.0 - nfy) + nfh * 0.22))
                hs_lo = max(6, int(round(max(1.0 - ZOOM_MAX_BOX_H, 1.0 - expected_zh * 1.30) * height)))
                hs_hi = max(hs_lo + 1, int(round(min(1.0 - min_zh, 1.0 - expected_zh * 0.70) * height)))
                zh = max(min_zh, expected_zh)
                if hs_hi > hs_lo + 4:
                    best_y = int(hs_lo + np.argmax(h_prof[hs_lo:hs_hi]))
                    if float(h_prof[best_y]) >= 26.0:
                        zh = max(min_zh, min(ZOOM_MAX_BOX_H, 1.0 - float(best_y) / height))
                zy = max(0.0, 1.0 - zh)
            else:
                # Middle-edge webcam (ML/MR): keep vertically centered around the zoomed face
                zh = min(ZOOM_MAX_BOX_H, max(bh * 1.22, expected_zh, nfh * 1.65))
                zy = max(0.0, min(1.0 - zh, (nfy + nfh / 2.0) - zh / 2.0))
            return {"x": zx, "y": zy, "w": zw, "h": zh}

    # 3. Signal B: Pure border-shift detection (for low-detail/turned-head/synthetic frames)
    if is_left or is_right:
        # Preserve false-zoom rejection on unzoomed dark-hoodie + bright-IDE frames
        if (base_strength >= 42.0 and base_h_strength >= 38.0) or base_strength >= 48.0:
            return None

        if best_zoom_x is not None and best_zoom_v >= 42.0 and best_zoom_v >= base_strength * 1.45:
            zw = (float(best_zoom_x) / width) if is_left else (1.0 - float(best_zoom_x) / width)
            zx = 0.0 if is_left else (1.0 - zw)
            scale_ratio = zw / max(bw, 0.05)
            expected_zh = min(ZOOM_MAX_BOX_H, max(bh + 0.08, bh * scale_ratio))
            h_prof = _horizontal_edge_profile(gray, int(zx * width), int((zx + zw) * width))
            best_h_v = 0.0
            if is_top:
                hs_lo = min(height - 6, int(max(by + bh + 0.06, expected_zh * 0.70) * height))
                hs_hi = min(height - 6, int(min(ZOOM_MAX_BOX_H, expected_zh * 1.30) * height))
                if hs_hi > hs_lo + 4:
                    best_y = int(hs_lo + np.argmax(h_prof[hs_lo:hs_hi]))
                    best_h_v = float(h_prof[best_y])
                    zh = float(best_y) / height if best_h_v >= 32.0 else expected_zh
                else:
                    zh = expected_zh
                zy = 0.0
            else:
                hs_lo = max(6, int(max(1.0 - ZOOM_MAX_BOX_H, 1.0 - expected_zh * 1.30) * height))
                hs_hi = max(hs_lo + 1, int(min(by - 0.06, 1.0 - expected_zh * 0.70) * height))
                if hs_hi > hs_lo + 4:
                    best_y = int(hs_lo + np.argmax(h_prof[hs_lo:hs_hi]))
                    best_h_v = float(h_prof[best_y])
                    zh = (1.0 - float(best_y) / height) if best_h_v >= 32.0 else expected_zh
                else:
                    zh = expected_zh
                zy = max(0.0, 1.0 - zh)
            if best_h_v >= 32.0 or base_strength < 18.0:
                return {"x": zx, "y": zy, "w": zw, "h": zh}

    return None


def _probe_video_duration(video_path: Path) -> float:
    try:
        raw = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "csv=p=0", str(video_path),
            ],
            text=True,
        )
        return max(0.0, float(raw.strip().splitlines()[0]))
    except Exception:
        return 0.0


def _sample_timeline_frames_ffmpeg(
    video_path: Path,
    eff_fps: float,
    max_w: int = 640,
) -> list[tuple[float, np.ndarray]]:
    """Fast FFmpeg-based frame sampler that uses exact presentation timestamps."""
    out: list[tuple[float, np.ndarray]] = []
    try:
        with tempfile.TemporaryDirectory(prefix="clip_zoom_") as tmpdir:
            pattern = str(Path(tmpdir) / "f_%05d.jpg")
            subprocess.check_call(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(video_path),
                    "-vf", f"fps={eff_fps:.4f},scale='min({max_w},iw)':-2",
                    "-q:v", "4",
                    pattern,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            step = 1.0 / eff_fps
            for idx, jpg in enumerate(sorted(Path(tmpdir).glob("f_*.jpg"))):
                img = cv2.imread(str(jpg))
                if img is not None:
                    out.append(((idx + 0.5) * step, img))
    except Exception:
        return []
    return out


def detect_facecam_timeline(
    video_path: Path,
    base_overlay: dict | None,
    sample_fps: float = 1.0,
    min_segment_s: float = 1.0,
) -> list[dict]:
    """Track corner facecam over time to detect editor punch-in zooms for gameplay_stack.

    Returns a list of contiguous segments ``[{"start", "end", "overlay", "is_zoom", "frames"}, ...]``.
    When no zoom is detected, returns a single segment covering the whole clip with ``is_zoom=False``.
    """
    if not base_overlay:
        return []
    video_path = Path(video_path)
    duration = _probe_video_duration(video_path)
    if duration <= 0.0:
        capture = cv2.VideoCapture(str(video_path))
        if not capture.isOpened():
            return []
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0) or 30.0
        duration = frame_count / fps if frame_count > 0 else 0.0
        capture.release()
    if duration <= 0.0:
        return []

    eff_fps = max(float(sample_fps), 2.0 if duration <= 6.0 else 1.0)
    raw_frames = _sample_timeline_frames_ffmpeg(video_path, eff_fps, max_w=640)

    samples: list[dict] = []
    if raw_frames:
        for stamp, frame in raw_frames:
            if stamp > duration + 0.5:
                break
            zbox = detect_zoom_facecam_box(frame, base_overlay)
            samples.append({
                "t": min(duration, stamp),
                "frame": frame,
                "zoom_box": zbox,
                "is_zoom": zbox is not None,
            })
    else:
        capture = cv2.VideoCapture(str(video_path))
        if not capture.isOpened():
            return []
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0) or 30.0
        step = 1.0 / eff_fps
        stamps: list[float] = []
        t = step * 0.5
        while t < duration:
            stamps.append(t)
            t += step
        if not stamps:
            stamps = [duration / 2.0]
        target_frames = [max(0, int(round(stamp * fps))) for stamp in stamps]
        try:
            frame_idx = 0
            t_ptr = 0
            while t_ptr < len(target_frames):
                target = target_frames[t_ptr]
                if frame_idx < target:
                    if not capture.grab():
                        break
                    frame_idx += 1
                    continue
                ok, frame = capture.read()
                if not ok or frame is None:
                    break
                small = _downscale_for_detect(frame, max_w=640)
                zbox = detect_zoom_facecam_box(small, base_overlay)
                samples.append({
                    "t": stamps[t_ptr],
                    "frame": small,
                    "zoom_box": zbox,
                    "is_zoom": zbox is not None,
                })
                frame_idx += 1
                t_ptr += 1
                while t_ptr < len(target_frames) and target_frames[t_ptr] < frame_idx:
                    t_ptr += 1
        finally:
            capture.release()

    if not samples:
        return [{"start": 0.0, "end": duration, "overlay": dict(base_overlay), "is_zoom": False, "frames": []}]

    # 3-tap majority filter to eliminate single-frame flicker
    states = [s["is_zoom"] for s in samples]
    if len(states) >= 3:
        smoothed = list(states)
        for i in range(1, len(states) - 1):
            if states[i - 1] == states[i + 1] and states[i] != states[i - 1]:
                smoothed[i] = states[i - 1]
        states = smoothed

    if not any(states):
        return [{
            "start": 0.0,
            "end": duration,
            "overlay": dict(base_overlay),
            "is_zoom": False,
            "frames": [s["frame"] for s in samples[::max(1, len(samples) // 5)]][:5],
        }]

    # Build contiguous runs, also splitting when zoom scale changes significantly (>7% width shift)
    runs: list[dict] = []
    for idx, is_zoom in enumerate(states):
        seg_start = 0.0 if idx == 0 else (samples[idx - 1]["t"] + samples[idx]["t"]) / 2.0
        seg_end = duration if idx == len(states) - 1 else (samples[idx]["t"] + samples[idx + 1]["t"]) / 2.0
        cur_w = float(samples[idx]["zoom_box"]["w"]) if (is_zoom and samples[idx]["zoom_box"]) else None
        same_run = bool(runs and runs[-1]["is_zoom"] == is_zoom)
        if same_run and is_zoom and cur_w is not None and runs[-1].get("ref_w") is not None:
            if abs(cur_w - runs[-1]["ref_w"]) > 0.07:
                same_run = False
        if same_run:
            runs[-1]["end"] = seg_end
            runs[-1]["items"].append(samples[idx])
        else:
            runs.append({
                "start": seg_start,
                "end": seg_end,
                "is_zoom": is_zoom,
                "ref_w": cur_w,
                "items": [samples[idx]],
            })

    # Merge ultra-short runs (< min_segment_s) into neighbors
    merged_runs: list[dict] = []
    for run in runs:
        if merged_runs and (run["end"] - run["start"]) < min_segment_s:
            merged_runs[-1]["end"] = run["end"]
            merged_runs[-1]["items"].extend(run["items"])
        else:
            merged_runs.append(run)
    if len(merged_runs) > 1 and (merged_runs[0]["end"] - merged_runs[0]["start"]) < min_segment_s:
        merged_runs[1]["start"] = 0.0
        merged_runs[1]["items"] = merged_runs[0]["items"] + merged_runs[1]["items"]
        merged_runs.pop(0)

    segments: list[dict] = []
    for run in merged_runs:
        zboxes = [it["zoom_box"] for it in run["items"] if it["zoom_box"] is not None]
        overlay = _median_box(zboxes) if (run["is_zoom"] and zboxes) else dict(base_overlay)
        frames = [it["frame"] for it in run["items"][::max(1, len(run["items"]) // 5)]][:5]
        segments.append({
            "start": round(float(run["start"]), 3),
            "end": round(float(run["end"]), 3),
            "overlay": overlay,
            "is_zoom": bool(run["is_zoom"] and zboxes),
            "frames": frames,
        })
    return segments


def _snap_overlay_borders(image: np.ndarray, face: dict) -> dict:
    """Snap a corner face detection to the exact webcam rectangle via Sobel border peaks.

    Allows tighter bounds (down to 0.14 x 0.14) than expand_overlay_box's 0.24 x 0.22 floor
    whenever a real webcam border is detected, eliminating IDE/chat bleed.
    """
    coarse = expand_overlay_box(face, min_w=0.14, min_h=0.14)
    if image is None or getattr(image, "size", 0) == 0:
        return coarse
    h, w = image.shape[:2]
    if w < 32 or h < 32:
        return coarse

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    fx, fy, fw, fh = float(face["x"]), float(face["y"]), float(face["w"]), float(face["h"])
    fcx, fcy = fx + fw / 2.0, fy + fh / 2.0
    is_left = fcx <= 0.45
    is_right = fcx >= 0.55
    is_top = fcy <= 0.45

    # Search for inner vertical webcam border strictly OUTSIDE the face + safety margin
    ox, oy, ow, oh = coarse["x"], coarse["y"], coarse["w"], coarse["h"]
    y0 = max(0, int(round(oy * h)))
    y1 = min(h, max(y0 + 8, int(round((oy + oh) * h))))
    vprof = _vertical_edge_profile(gray, y0, y1)

    min_right = min(OVERLAY_MAX_BOX_W, fx + fw + fw * 0.35)
    max_left = max(1.0 - OVERLAY_MAX_BOX_W, fx - fw * 0.35)
    min_bottom = min(OVERLAY_MAX_BOX_H, fy + fh + fh * 0.20)
    max_top = max(1.0 - OVERLAY_MAX_BOX_H, fy - fh * 0.20)

    if is_left:
        lo_x = max(8, int(round(max(0.14, min_right) * w)))
        hi_x = min(w - 4, int(round(min(OVERLAY_MAX_BOX_W, max(ow + 0.08, 0.34)) * w)))
        if hi_x > lo_x + 4:
            edge = int(lo_x + np.argmax(vprof[lo_x:hi_x]))
            if float(vprof[edge]) >= 34.0:
                ox = 0.0
                ow = max(min_right, min(OVERLAY_MAX_BOX_W, float(edge) / w))
        ow = max(ow, min_right)
    elif is_right:
        lo_x = max(4, int(round(max(1.0 - OVERLAY_MAX_BOX_W, min(ox - 0.08, 0.66)) * w)))
        hi_x = min(w - 8, int(round(min(0.86, max_left) * w)))
        if hi_x > lo_x + 4:
            edge = int(lo_x + np.argmax(vprof[lo_x:hi_x]))
            if float(vprof[edge]) >= 34.0:
                ox = max(1.0 - OVERLAY_MAX_BOX_W, min(max_left, float(edge) / w))
                ow = max(0.14, 1.0 - ox)
        if ox > max_left:
            ox = max_left
            ow = 1.0 - ox

    # Search for inner horizontal webcam border strictly over [ox, ox + ow] outside the face
    x0 = max(0, int(round(ox * w)))
    x1 = min(w, max(x0 + 8, int(round((ox + ow) * w))))
    hprof = _horizontal_edge_profile(gray, x0, x1)

    if is_top:
        lo_y = max(8, int(round(max(0.14, min_bottom) * h)))
        hi_y = min(h - 4, int(round(min(OVERLAY_MAX_BOX_H, max(oh + 0.08, 0.34)) * h)))
        if hi_y > lo_y + 4:
            edge = int(lo_y + np.argmax(hprof[lo_y:hi_y]))
            if float(hprof[edge]) >= 30.0:
                oy = 0.0
                oh = max(min_bottom, min(OVERLAY_MAX_BOX_H, float(edge) / h))
        oh = max(oh, min_bottom)
    else:
        lo_y = max(4, int(round(max(1.0 - OVERLAY_MAX_BOX_H, min(oy - 0.08, 0.66)) * h)))
        hi_y = min(h - 8, int(round(min(0.86, max_top) * h)))
        if hi_y > lo_y + 4:
            edge = int(lo_y + np.argmax(hprof[lo_y:hi_y]))
            if float(hprof[edge]) >= 30.0:
                oy = max(1.0 - OVERLAY_MAX_BOX_H, min(max_top, float(edge) / h))
                oh = max(0.14, 1.0 - oy)
        if oy > max_top:
            oy = max_top
            oh = 1.0 - oy

    snapped = {"x": ox, "y": oy, "w": ow, "h": oh}
    refined = trim_overlay_box(image, snapped)
    # Never let trim_overlay_box slice into the detected face + margin
    if refined is not None:
        if (
            refined["x"] <= fx - fw * 0.10
            and refined["x"] + refined["w"] >= fx + fw + fw * 0.15
            and refined["y"] <= fy - fh * 0.08
            and refined["y"] + refined["h"] >= fy + fh + fh * 0.10
        ):
            return refined
    return snapped


def _median_point(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    if not points:
        return None
    xs = sorted(p[0] for p in points)
    ys = sorted(p[1] for p in points)
    mid = len(xs) // 2
    return (xs[mid], ys[mid])


def _overlay_quadrant(overlay: dict | None) -> str | None:
    if not overlay:
        return None
    cx = float(overlay["x"]) + float(overlay["w"]) / 2.0
    cy = float(overlay["y"]) + float(overlay["h"]) / 2.0
    if cx <= 0.42 and cy <= 0.46:
        return "TL"
    if cx >= 0.58 and cy <= 0.46:
        return "TR"
    if cx <= 0.42 and cy >= 0.54:
        return "BL"
    if cx >= 0.58 and cy >= 0.54:
        return "BR"
    if cx <= 0.30:
        return "ML"
    if cx >= 0.70:
        return "MR"
    if cy <= 0.30:
        return "TC"
    if cy >= 0.70:
        return "BC"
    return "TL"


def _snap_temporal_overlay_borders(
    frames: list[np.ndarray],
    faces: list[dict],
    quadrant: str,
) -> tuple[dict, bool]:
    """Snap webcam rectangle via 40th-percentile temporal Sobel-X/Y static-edge maps.

    Encloses the 95th-percentile union of streamer faces in ``quadrant``.
    Returns ``(overlay_box, has_border)`` where ``has_border=False`` triggers the
    borderless / green-screen head-and-shoulders fallback.
    """
    if not faces:
        return {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.25}, False

    xs1 = [float(f["x"]) for f in faces]
    ys1 = [float(f["y"]) for f in faces]
    xs2 = [float(f["x"]) + float(f["w"]) for f in faces]
    ys2 = [float(f["y"]) + float(f["h"]) for f in faces]
    ws = sorted(float(f["w"]) for f in faces)
    hs = sorted(float(f["h"]) for f in faces)
    med_w = ws[len(ws) // 2]
    med_h = hs[len(hs) // 2]

    ux1 = float(np.percentile(xs1, 5))
    uy1 = float(np.percentile(ys1, 5))
    ux2 = float(np.percentile(xs2, 95))
    uy2 = float(np.percentile(ys2, 95))

    # Borderless / head-and-shoulders fallback box enclosing the 95th-pct face union
    pad_x = med_w * 0.85
    pad_top = med_h * 0.42
    pad_bot = med_h * 0.50
    fb_x1 = max(0.0, ux1 - pad_x)
    fb_y1 = max(0.0, uy1 - pad_top)
    fb_x2 = min(1.0, ux2 + pad_x)
    fb_y2 = min(1.0, uy2 + pad_bot)
    is_left = quadrant in {"TL", "BL", "ML"}
    is_right = quadrant in {"TR", "BR", "MR"}
    is_top = quadrant in {"TL", "TR", "TC"}
    is_bot = quadrant in {"BL", "BR", "BC"}

    if is_left and fb_x1 <= 0.16:
        fb_x1 = 0.0
    if is_right and fb_x2 >= 0.84:
        fb_x2 = 1.0
    if is_top and fb_y1 <= 0.16:
        fb_y1 = 0.0
    if is_bot and fb_y2 >= 0.84:
        fb_y2 = 1.0

    fb_w = min(OVERLAY_MAX_BOX_W, max(0.14, fb_x2 - fb_x1))
    fb_h = min(OVERLAY_MAX_BOX_H, max(0.14, fb_y2 - fb_y1))
    if is_left:
        fb_x1 = 0.0
    elif is_right:
        fb_x1 = max(0.0, 1.0 - fb_w)
    if is_top:
        fb_y1 = 0.0
    elif is_bot:
        fb_y1 = max(0.0, 1.0 - fb_h)
    fallback_box = {"x": fb_x1, "y": fb_y1, "w": fb_w, "h": fb_h}

    valid_frames = [f for f in frames if f is not None and getattr(f, "size", 0) > 0]
    if not valid_frames:
        return fallback_box, False

    ref_h, ref_w = valid_frames[0].shape[:2]
    if ref_w < 32 or ref_h < 32:
        return fallback_box, False

    sx_list = []
    sy_list = []
    step = max(1, len(valid_frames) // 24)
    for fr in valid_frames[::step]:
        if fr.shape[:2] != (ref_h, ref_w):
            fr = cv2.resize(fr, (ref_w, ref_h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        sx_list.append(np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)))
        sy_list.append(np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)))

    sx_static = np.percentile(np.stack(sx_list, axis=0), 40, axis=0)
    sy_static = np.percentile(np.stack(sy_list, axis=0), 40, axis=0)

    ox, oy, ow, oh = fallback_box["x"], fallback_box["y"], fallback_box["w"], fallback_box["h"]
    min_right = min(OVERLAY_MAX_BOX_W, ux2 + med_w * 0.25)
    max_left = max(1.0 - OVERLAY_MAX_BOX_W, ux1 - med_w * 0.25)
    min_bottom = min(OVERLAY_MAX_BOX_H, uy2 + med_h * 0.20)
    max_top = max(1.0 - OVERLAY_MAX_BOX_H, uy1 - med_h * 0.20)

    found_v = False
    found_h = False

    y0 = max(0, int(round(oy * ref_h)))
    y1 = min(ref_h, max(y0 + 8, int(round((oy + oh) * ref_h))))
    vprof = np.mean(sx_static[y0:y1, :], axis=0)

    if is_left:
        lo_x = max(8, int(round(max(0.14, min_right) * ref_w)))
        hi_x = min(ref_w - 4, int(round(OVERLAY_MAX_BOX_W * ref_w)))
        if hi_x > lo_x + 4:
            edge = int(lo_x + np.argmax(vprof[lo_x:hi_x]))
            if float(vprof[edge]) >= 28.0:
                ox = 0.0
                ow = max(min_right, min(OVERLAY_MAX_BOX_W, float(edge) / ref_w))
                found_v = True
    elif is_right:
        lo_x = max(4, int(round((1.0 - OVERLAY_MAX_BOX_W) * ref_w)))
        hi_x = min(ref_w - 8, int(round(min(0.86, max_left) * ref_w)))
        if hi_x > lo_x + 4:
            edge = int(lo_x + np.argmax(vprof[lo_x:hi_x]))
            if float(vprof[edge]) >= 28.0:
                ox = max(1.0 - OVERLAY_MAX_BOX_W, min(max_left, float(edge) / ref_w))
                ow = max(0.14, 1.0 - ox)
                found_v = True

    x0 = max(0, int(round(ox * ref_w)))
    x1 = min(ref_w, max(x0 + 8, int(round((ox + ow) * ref_w))))
    hprof = np.mean(sy_static[:, x0:x1], axis=1)

    if is_top:
        lo_y = max(8, int(round(max(0.14, min_bottom) * ref_h)))
        hi_y = min(ref_h - 4, int(round(OVERLAY_MAX_BOX_H * ref_h)))
        if hi_y > lo_y + 4:
            edge = int(lo_y + np.argmax(hprof[lo_y:hi_y]))
            if float(hprof[edge]) >= 26.0:
                oy = 0.0
                oh = max(min_bottom, min(OVERLAY_MAX_BOX_H, float(edge) / ref_h))
                found_h = True
    elif is_bot:
        lo_y = max(4, int(round((1.0 - OVERLAY_MAX_BOX_H) * ref_h)))
        hi_y = min(ref_h - 8, int(round(min(0.86, max_top) * ref_h)))
        if hi_y > lo_y + 4:
            edge = int(lo_y + np.argmax(hprof[lo_y:hi_y]))
            if float(hprof[edge]) >= 26.0:
                oy = max(1.0 - OVERLAY_MAX_BOX_H, min(max_top, float(edge) / ref_h))
                oh = max(0.14, 1.0 - oy)
                found_h = True

    has_border = bool(found_v or found_h)
    return {"x": ox, "y": oy, "w": ow, "h": oh}, has_border


def _has_intact_overlay_border(frame: np.ndarray | None, overlay: dict | None) -> bool:
    if frame is None or not overlay or getattr(frame, "size", 0) == 0:
        return False
    h, w = frame.shape[:2]
    if w < 32 or h < 32:
        return False
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bx, by, bw, bh = float(overlay["x"]), float(overlay["y"]), float(overlay["w"]), float(overlay["h"])
    bcx = bx + bw / 2.0
    is_left = bcx <= 0.45
    y0 = max(0, int(round(by * h)))
    y1 = min(h, max(y0 + 8, int(round((by + bh) * h))))
    vprof = _vertical_edge_profile(gray, y0, y1)
    edge_x = int(round((bx + bw) * w)) if is_left else int(round(bx * w))
    tol = max(4, int(round(0.02 * w)))
    lo = max(0, edge_x - tol)
    hi = min(w, edge_x + tol + 1)
    v_str = float(np.max(vprof[lo:hi])) if hi > lo else 0.0
    return v_str >= 28.0


def _pick_face_inside(dets: list[dict], box: dict, fw: int, fh: int) -> tuple[dict, tuple[float, float]] | None:
    if not dets or not box:
        return None
    bx1, by1 = float(box["x"]), float(box["y"])
    bx2, by2 = bx1 + float(box["w"]), by1 + float(box["h"])
    cands = []
    for det in dets:
        nf = _norm_box(det["x"], det["y"], det["w"], det["h"], fw, fh)
        ncx = float(det["cx"]) / fw
        ncy = (float(det["y"]) + float(det["h"]) * 0.56) / fh
        if bx1 - 0.04 <= ncx <= bx2 + 0.04 and by1 - 0.04 <= ncy <= by2 + 0.04:
            cands.append((nf, (ncx, ncy)))
    if not cands:
        return None
    return max(cands, key=lambda item: item[0]["w"] * item[0]["h"])


def detect_chat_column(frames: list, overlay: dict | None) -> dict | None:
    """Detect a vertical chat strip aligned directly below or above ``overlay``."""
    if not frames or not overlay:
        return None
    valid = [f for f in frames if f is not None and getattr(f, "size", 0) > 0]
    if not valid:
        return None
    ox = float(overlay["x"])
    oy = float(overlay["y"])
    ow = float(overlay["w"])
    oh = float(overlay["h"])
    cx = ox + ow / 2.0
    cy = oy + oh / 2.0
    if not (cx <= 0.42 or cx >= 0.58):
        return None

    # Strip aligned horizontally with overlay, extending below (if top) or above (if bottom)
    strip_x = 0.0 if cx <= 0.42 else max(0.0, ox)
    strip_w = (ox + ow) if cx <= 0.42 else min(1.0 - strip_x, 1.0 - ox)
    if cy <= 0.50:
        strip_y = min(0.95, oy + oh)
        strip_h = max(0.0, 1.0 - strip_y)
    else:
        strip_y = 0.0
        strip_h = max(0.0, oy)
    if strip_w < 0.08 or strip_h < 0.18:
        return None

    text_hits = 0
    for fr in valid[:5]:
        h, w = fr.shape[:2]
        x0 = max(0, int(round(strip_x * w)))
        y0 = max(0, int(round(strip_y * h)))
        x1 = min(w, max(x0 + 4, int(round((strip_x + strip_w) * w))))
        y1 = min(h, max(y0 + 4, int(round((strip_y + strip_h) * h))))
        roi = fr[y0:y1, x0:x1]
        if roi.size == 0:
            continue
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        if float(gray.std()) < 22.0:
            continue
        hy = np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3))
        edges = cv2.Canny(gray, 50, 150)
        if float(edges.mean()) / 255.0 >= 0.018 and float(np.mean(hy)) >= 8.0:
            text_hits += 1

    if text_hits >= max(1, (len(valid[:5]) + 1) // 2):
        return {"x": strip_x, "y": strip_y, "w": strip_w, "h": strip_h}
    return None


def _rects_intersect(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    if aw <= 0 or ah <= 0 or bw <= 0 or bh <= 0:
        return False
    return (ax1 < bx1 + bw) and (ax1 + aw > bx1) and (ay1 < by1 + bh) and (ay1 + ah > by1)


def _even_int(v: int) -> int:
    v = int(v)
    return v if v % 2 == 0 else v - 1


def _fit_aspect_inside(
    rx: int,
    ry: int,
    rw: int,
    rh: int,
    target_aspect: float,
    cx: float,
    cy: float,
    scale_zoom: float = 1.0,
) -> tuple[int, int, int, int]:
    rx_e = rx + (rx % 2)
    ry_e = ry + (ry % 2)
    rw_e = (rx + rw) - rx_e
    rh_e = (ry + rh) - ry_e
    if rw_e <= 2 or rh_e <= 2:
        return (rx_e, ry_e, max(2, _even_int(rw_e)), max(2, _even_int(rh_e)))
    reg_aspect = rw_e / float(rh_e)
    if reg_aspect > target_aspect:
        base_h = rh_e
        base_w = int(round(rh_e * target_aspect))
    else:
        base_w = rw_e
        base_h = int(round(rw_e / target_aspect))
    zoom = max(1.0, min(1.22, float(scale_zoom)))
    cw = max(2, min(_even_int(int(round(base_w / zoom))), _even_int(rw_e)))
    ch = max(2, min(_even_int(int(round(base_h / zoom))), _even_int(rh_e)))
    x = int(round(cx - cw / 2.0))
    y = int(round(cy - ch / 2.0))
    x = max(rx_e, min(_even_int(x), rx_e + _even_int(rw_e) - cw))
    y = max(ry_e, min(_even_int(y), ry_e + _even_int(rh_e) - ch))
    if x < rx_e:
        x = rx_e
    if y < ry_e:
        y = ry_e
    if x + cw > rx + rw:
        cw = max(2, _even_int(rx + rw - x))
    if y + ch > ry + rh:
        ch = max(2, _even_int(ry + rh - y))
    return (x, y, cw, ch)


def compute_bottom_focus_crop(
    width: int,
    height: int,
    overlay: dict | None,
    frames: list | None = None,
    chat_box: dict | None = None,
    prev_crop: tuple[int, int, int, int] | None = None,
) -> tuple[int, int, int, int]:
    """Compute a bottom-panel (1080x1152) crop strictly disjoint from ``overlay`` (+ padding).

    Uses a 2D integral-image Focus Energy Map (0.35 edges + 0.30 luminance/colorfulness
    + 0.25 temporal motion + 0.10 center/away-from-webcam prior) with bounded modal zoom
    (<= 1.22x) and 6% temporal hysteresis. Falls back to clean geometric midpoint when
    ``frames`` is empty or ``None``.
    """
    target_aspect = 1080.0 / 1152.0
    width = max(4, int(width))
    height = max(4, int(height))

    if not overlay:
        if not frames:
            return _fit_aspect_inside(0, 0, width, height, target_aspect, width / 2.0, height / 2.0)
        w_padded = (0, 0, 0, 0)
        safe_regions = [(0, 0, width, height)]
    else:
        fx = max(0, min(int(round(float(overlay["x"]) * width)), width - 2))
        fy = max(0, min(int(round(float(overlay["y"]) * height)), height - 2))
        fw = max(2, min(int(round(float(overlay["w"]) * width)), width - fx))
        fh = max(2, min(int(round(float(overlay["h"]) * height)), height - fy))
        pad = max(10, int(round(0.008 * width)))
        wx1 = max(0, fx - pad)
        wy1 = max(0, fy - pad)
        wx2 = min(width, fx + fw + pad)
        wy2 = min(height, fy + fh + pad)
        w_padded = (wx1, wy1, wx2 - wx1, wy2 - wy1)

        # Geometric midpoint fallback when no frames are provided
        valid_frames = [f for f in (frames or []) if f is not None and getattr(f, "size", 0) > 0]
        if not valid_frames:
            cx = fx + fw / 2.0
            cy = fy + fh / 2.0
            if cx >= 0.60 * width:
                raw_reg = (0, 0, fx, height)
                safe_reg = (0, 0, wx1, height)
            elif cx <= 0.40 * width:
                raw_reg = (fx + fw, 0, width - (fx + fw), height)
                safe_reg = (wx2, 0, width - wx2, height)
            elif cy <= 0.40 * height:
                raw_reg = (0, fy + fh, width, height - (fy + fh))
                safe_reg = (0, wy2, width, height - wy2)
            else:
                opts = (
                    (0, 0, wx1, height),
                    (wx2, 0, width - wx2, height),
                    (0, 0, width, wy1),
                    (0, wy2, width, height - wy2),
                )
                safe_reg = max(opts, key=lambda b: max(0, b[2]) * max(0, b[3]))
                raw_reg = safe_reg
            if safe_reg[2] < 4 or safe_reg[3] < 4 or (safe_reg[2] * safe_reg[3]) < int(0.18 * width * height):
                # Fallback to unpadded disjoint region
                safe_reg = raw_reg
            mid_cx = raw_reg[0] + raw_reg[2] / 2.0
            mid_cy = raw_reg[1] + raw_reg[3] / 2.0
            crop = _fit_aspect_inside(
                safe_reg[0], safe_reg[1], safe_reg[2], safe_reg[3], target_aspect, mid_cx, mid_cy
            )
            if _rects_intersect(crop, w_padded) and safe_reg[2] >= 4 and safe_reg[3] >= 4:
                crop = _fit_aspect_inside(
                    safe_reg[0], safe_reg[1], safe_reg[2], safe_reg[3], target_aspect,
                    safe_reg[0] + safe_reg[2] / 2.0, safe_reg[1] + safe_reg[3] / 2.0,
                )
            return crop

        # Build disjoint horizontal & vertical safe complement rectangles
        cand_regions = [
            (0, 0, wx1, height),
            (wx2, 0, width - wx2, height),
            (0, 0, width, wy1),
            (0, wy2, width, height - wy2),
        ]
        # If chat_box is present, also trim it from horizontal/vertical complements where disjoint
        chat_rect = None
        if chat_box:
            cx0 = max(0, int(round(float(chat_box["x"]) * width)))
            cy0 = max(0, int(round(float(chat_box["y"]) * height)))
            cw0 = max(0, min(width - cx0, int(round(float(chat_box["w"]) * width))))
            ch0 = max(0, min(height - cy0, int(round(float(chat_box["h"]) * height))))
            if cw0 > 0 and ch0 > 0:
                chat_rect = (cx0, cy0, cw0, ch0)

        safe_regions = []
        for rx, ry, rw, rh in cand_regions:
            if rw < 64 or rh < 64 or (rw * rh) < int(0.16 * width * height):
                continue
            if chat_rect is not None and _rects_intersect((rx, ry, rw, rh), chat_rect):
                # Trim chat column from top/bottom complement strips if chat is on left/right edge
                if chat_rect[0] <= int(0.05 * width) and chat_rect[0] + chat_rect[2] < rx + rw - 64:
                    new_rx = max(rx, chat_rect[0] + chat_rect[2])
                    rw = (rx + rw) - new_rx
                    rx = new_rx
                elif chat_rect[0] + chat_rect[2] >= int(0.95 * width) and chat_rect[0] > rx + 64:
                    rw = min(rw, chat_rect[0] - rx)
            if rw >= 64 and rh >= 64:
                safe_regions.append((rx, ry, rw, rh))

        if not safe_regions:
            opts = [
                (0, 0, wx1, height),
                (wx2, 0, width - wx2, height),
                (0, 0, width, wy1),
                (0, wy2, width, height - wy2),
            ]
            best_opt = max(opts, key=lambda b: max(0, b[2]) * max(0, b[3]))
            if best_opt[2] >= 4 and best_opt[3] >= 4:
                safe_regions = [best_opt]
            else:
                safe_regions = [(0, 0, width, height)]

    valid_frames = [f for f in (frames or []) if f is not None and getattr(f, "size", 0) > 0]
    if not valid_frames:
        best_reg = max(safe_regions, key=lambda b: b[2] * b[3])
        return _fit_aspect_inside(
            best_reg[0], best_reg[1], best_reg[2], best_reg[3], target_aspect,
            best_reg[0] + best_reg[2] / 2.0, best_reg[1] + best_reg[3] / 2.0,
        )

    # Build Focus Energy Map at working resolution (320px wide)
    work_w = min(320, width)
    work_h = max(32, int(round(work_w * height / float(width))))
    sx_scale = work_w / float(width)
    sy_scale = work_h / float(height)

    grays = []
    edge_acc = np.zeros((work_h, work_w), dtype=np.float32)
    luma_color_acc = np.zeros((work_h, work_w), dtype=np.float32)
    for fr in valid_frames[:5]:
        sm = cv2.resize(fr, (work_w, work_h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY).astype(np.float32)
        grays.append(g)
        gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
        mag = np.sqrt(gx * gx + gy * gy)
        edge_acc += mag / (float(np.percentile(mag, 98)) + 1e-5)

        med_g = float(np.median(g))
        luma_c = np.abs(g - med_g)
        luma_c = luma_c / (float(np.percentile(luma_c, 98)) + 1e-5)
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV).astype(np.float32)
        sat = hsv[:, :, 1] / 255.0
        luma_color_acc += 0.65 * np.clip(luma_c, 0.0, 1.5) + 0.35 * sat

    n_fr = float(len(grays))
    edge_map = np.clip(edge_acc / n_fr, 0.0, 1.5)
    lc_map = np.clip(luma_color_acc / n_fr, 0.0, 1.5)
    mean_gray = np.mean(np.stack(grays, axis=0), axis=0)

    motion_map = np.zeros((work_h, work_w), dtype=np.float32)
    if len(grays) >= 2:
        for i in range(1, len(grays)):
            diff = np.abs(grays[i] - grays[i - 1])
            motion_map += diff / (float(np.percentile(diff, 98)) + 1e-5)
        motion_map = np.clip(motion_map / float(len(grays) - 1), 0.0, 1.5)

    # Center / away-from-webcam prior (0.10)
    yy, xx = np.mgrid[0:work_h, 0:work_w].astype(np.float32)
    prior_map = np.exp(-(((xx / work_w - 0.5) ** 2) / 0.25 + ((yy / work_h - 0.5) ** 2) / 0.35))

    energy = (0.35 * edge_map + 0.30 * lc_map + 0.25 * motion_map + 0.10 * prior_map).astype(np.float32)

    # Zero out exclusion zones in energy map
    if w_padded[2] > 0 and w_padded[3] > 0:
        ex1 = max(0, int(np.floor(w_padded[0] * sx_scale)))
        ey1 = max(0, int(np.floor(w_padded[1] * sy_scale)))
        ex2 = min(work_w, int(np.ceil((w_padded[0] + w_padded[2]) * sx_scale)))
        ey2 = min(work_h, int(np.ceil((w_padded[1] + w_padded[3]) * sy_scale)))
        energy[ey1:ey2, ex1:ex2] = 0.0

    integral_e = cv2.integral(energy)
    # Dark/flat background mask for bounded modal zoom check (>40% dark flat)
    dark_flat = ((mean_gray < 35.0) & (edge_map < 0.15)).astype(np.float32)
    integral_dark = cv2.integral(dark_flat)

    def _rect_sum(integ: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> float:
        return float(integ[y2, x2] - integ[y1, x2] - integ[y2, x1] + integ[y1, x1])

    best_score = -1.0
    best_crop: tuple[int, int, int, int] | None = None

    for rx, ry, rw, rh in safe_regions:
        # Base 1.0x window size in full-res px
        reg_aspect = rw / float(rh)
        if reg_aspect > target_aspect:
            base_h = rh
            base_w = int(round(rh * target_aspect))
        else:
            base_w = rw
            base_h = int(round(rw / target_aspect))

        for zoom in (1.0, 1.12, 1.22):
            cw = max(4, min(_even_int(int(round(base_w / zoom))), _even_int(rw)))
            ch = max(4, min(_even_int(int(round(base_h / zoom))), _even_int(rh)))
            sw = max(2, int(round(cw * sx_scale)))
            sh = max(2, int(round(ch * sy_scale)))
            srx1 = max(0, int(np.ceil(rx * sx_scale)))
            sry1 = max(0, int(np.ceil(ry * sy_scale)))
            srx2 = min(work_w, int(np.floor((rx + rw) * sx_scale)))
            sry2 = min(work_h, int(np.floor((ry + rh) * sy_scale)))
            if srx2 - srx1 < sw or sry2 - sry1 < sh:
                continue

            step_x = max(1, (srx2 - srx1 - sw) // 24) if (srx2 - srx1 - sw) > 0 else 1
            step_y = max(1, (sry2 - sry1 - sh) // 16) if (sry2 - sry1 - sh) > 0 else 1

            xs = list(range(srx1, srx2 - sw + 1, step_x))
            if (srx2 - sw) not in xs:
                xs.append(srx2 - sw)
            ys = list(range(sry1, sry2 - sh + 1, step_y))
            if (sry2 - sh) not in ys:
                ys.append(sry2 - sh)

            for sy0 in ys:
                for sx0 in xs:
                    area = float(sw * sh)
                    mean_e = _rect_sum(integral_e, sx0, sy0, sx0 + sw, sy0 + sh) / max(1.0, area)
                    if zoom > 1.0:
                        # Only allow bounded modal zoom when >40% of the 1.0x region is flat dark background
                        dark_ratio = _rect_sum(integral_dark, srx1, sry1, srx2, sry2) / max(
                            1.0, float((srx2 - srx1) * (sry2 - sry1))
                        )
                        if dark_ratio <= 0.40:
                            continue
                        # Small bonus only if zoomed window significantly increases mean focus energy
                        score = mean_e * (0.96 if zoom > 1.15 else 0.98)
                    else:
                        score = mean_e
                    if score > best_score:
                        best_score = score
                        full_cx = (sx0 + sw / 2.0) / sx_scale
                        full_cy = (sy0 + sh / 2.0) / sy_scale
                        best_crop = _fit_aspect_inside(
                            rx, ry, rw, rh, target_aspect, full_cx, full_cy, scale_zoom=zoom
                        )

    if best_crop is None:
        best_reg = max(safe_regions, key=lambda b: b[2] * b[3])
        best_crop = _fit_aspect_inside(
            best_reg[0], best_reg[1], best_reg[2], best_reg[3], target_aspect,
            best_reg[0] + best_reg[2] / 2.0, best_reg[1] + best_reg[3] / 2.0,
        )

    # 6% temporal hysteresis to suppress micro-jitter across segments
    if prev_crop is not None and not _rects_intersect(prev_crop, w_padded):
        px, py, pw, ph = prev_crop
        bx, by, bw, bh = best_crop
        pcx, pcy = px + pw / 2.0, py + ph / 2.0
        bcx, bcy = bx + bw / 2.0, by + bh / 2.0
        if (
            abs(pcx - bcx) <= 0.06 * width
            and abs(pcy - bcy) <= 0.06 * height
            and abs(pw - bw) <= 0.06 * width
            and abs(ph - bh) <= 0.06 * height
        ):
            best_crop = prev_crop

    # Hard post-check invariant: bottom_crop MUST NEVER intersect W_padded
    if w_padded[2] > 0 and w_padded[3] > 0 and _rects_intersect(best_crop, w_padded):
        best_reg = max(safe_regions, key=lambda b: b[2] * b[3])
        best_crop = _fit_aspect_inside(
            best_reg[0], best_reg[1], best_reg[2], best_reg[3], target_aspect,
            best_reg[0] + best_reg[2] / 2.0, best_reg[1] + best_reg[3] / 2.0,
        )

    return best_crop


def analyze_clip_layout(
    video_path: Path,
    base_overlay: dict | None = None,
    sample_fps: float = 2.0,
    min_segment_s: float = 1.0,
    source_type: str = "gaming",
) -> dict:
    """Per-clip temporal facecam & screen layout analysis using YuNet + temporal Sobel snapping.

    Samples ``video_path`` at ``sample_fps`` (default 2.0 fps) with 0.25s boundary
    refinement around state transitions, locks onto the dominant streamer quadrant,
    detects punch-in zooms, classifies each segment into ``split_stack``,
    ``fullscreen_face``, or ``fullscreen_screen``, detects aligned chat columns, and
    precomputes hard-exclusion saliency ``bottom_crop`` rectangles.
    """
    video_path = Path(video_path)
    duration = _probe_video_duration(video_path)
    src_w, src_h = 0, 0
    cap = cv2.VideoCapture(str(video_path))
    if cap.isOpened():
        src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        if duration <= 0.0:
            fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0) or 30.0
            duration = fc / fps if fc > 0 else 0.0
        cap.release()

    if duration <= 0.0:
        return {
            "has_facecam": bool(base_overlay),
            "base_overlay": base_overlay,
            "quadrant": _overlay_quadrant(base_overlay),
            "has_border": bool(base_overlay),
            "segments": [],
        }

    eff_fps = max(float(sample_fps), 2.0)
    raw_frames = _sample_timeline_frames_ffmpeg(video_path, eff_fps, max_w=640)
    if not raw_frames:
        cap = cv2.VideoCapture(str(video_path))
        if cap.isOpened():
            step = 1.0 / eff_fps
            t = step * 0.5
            while t < duration:
                cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
                ok, frame = cap.read()
                if ok and frame is not None:
                    raw_frames.append((t, _downscale_for_detect(frame, max_w=640)))
                t += step
            cap.release()

    if not raw_frames:
        default_mode = "split_stack" if base_overlay else "fullscreen_screen"
        return {
            "has_facecam": bool(base_overlay),
            "base_overlay": base_overlay,
            "quadrant": _overlay_quadrant(base_overlay),
            "has_border": bool(base_overlay),
            "segments": [{
                "start": 0.0,
                "end": round(duration, 3),
                "mode": default_mode,
                "state": "corner_cam" if base_overlay else "no_cam",
                "overlay": dict(base_overlay) if base_overlay else None,
                "is_zoom": False,
                "face_box": None,
                "face_center": None,
                "chat_box": None,
                "bottom_crop": None,
                "frames": [],
            }],
        }

    if src_w <= 0 or src_h <= 0:
        src_h, src_w = raw_frames[0][1].shape[:2]

    # Pass 1: per-frame YuNet (or Haar fallback) detection & region clustering
    samples: list[dict] = []
    region_faces: dict[str, list[dict]] = {}
    region_frames: dict[str, list[np.ndarray]] = {}
    region_scores: dict[str, list[float]] = {}
    region_centers: dict[str, list[tuple[float, float]]] = {}

    for stamp, frame in raw_frames:
        if stamp > duration + 0.5:
            break
        fh, fw = frame.shape[:2]
        dets = _collect_faces_detailed(frame)
        norm_dets: list[dict] = []
        frame_overlay_cands: list[tuple[str, dict, tuple[float, float], float]] = []
        frame_full_cands: list[tuple[dict, tuple[float, float]]] = []

        for det in dets:
            nface = _norm_box(det["x"], det["y"], det["w"], det["h"], fw, fh)
            nface["score"] = float(det.get("score") or 0.55)
            ncenter = (float(det["cx"]) / fw, (float(det["y"]) + float(det["h"]) * 0.56) / fh)
            norm_dets.append({**nface, "cx": ncenter[0], "cy": ncenter[1]})
            region = classify_face_region(nface)
            if is_overlay_face(nface) and region in OVERLAY_REGIONS:
                frame_overlay_cands.append((region, nface, ncenter, nface["score"]))
            elif region == "fullscreen":
                frame_full_cands.append((nface, ncenter))

        # Record per-region detections (pick best face per region in this frame)
        seen_regions: dict[str, tuple[dict, tuple[float, float], float]] = {}
        for region, nf, nc, sc in frame_overlay_cands:
            prev = seen_regions.get(region)
            if prev is None or (nf["w"] * nf["h"] * sc > prev[0]["w"] * prev[0]["h"] * prev[2]):
                seen_regions[region] = (nf, nc, sc)
        for region, (nf, nc, sc) in seen_regions.items():
            region_faces.setdefault(region, []).append(nf)
            region_frames.setdefault(region, []).append(frame)
            region_scores.setdefault(region, []).append(sc)
            region_centers.setdefault(region, []).append(nc)

        samples.append({
            "t": min(duration, stamp),
            "frame": frame,
            "dets": dets,
            "norm_dets": norm_dets,
            "region_map": seen_regions,
            "full_cands": frame_full_cands,
            "state": "no_cam",
            "mode": "fullscreen_screen",
            "overlay": None,
            "face_box": None,
            "face_center": None,
            "is_zoom": False,
        })

    if not samples:
        return {
            "has_facecam": bool(base_overlay),
            "base_overlay": base_overlay,
            "quadrant": _overlay_quadrant(base_overlay),
            "has_border": bool(base_overlay),
            "segments": [],
        }

    # Dominant-quadrant locking: temporal_presence_count * mean_score * spatial_stability
    quadrant: str | None = None
    best_q_score = -1.0
    for region, flist in region_faces.items():
        presence = float(len(flist))
        mean_sc = float(np.mean(region_scores[region])) if region_scores[region] else 0.5
        cs = region_centers[region]
        std_cx = float(np.std([p[0] for p in cs])) if len(cs) >= 2 else 0.0
        std_cy = float(np.std([p[1] for p in cs])) if len(cs) >= 2 else 0.0
        stability = 1.0 / (1.0 + 10.0 * (std_cx + std_cy))
        q_score = presence * mean_sc * stability
        if q_score > best_q_score:
            best_q_score = q_score
            quadrant = region

    has_border = False
    base_face: dict | None = None
    inferred_base: dict | None = None
    if quadrant is not None and region_faces.get(quadrant):
        q_faces = region_faces[quadrant]
        base_face = _median_box(q_faces)
        inferred_base, has_border = _snap_temporal_overlay_borders(
            region_frames[quadrant], q_faces, quadrant
        )
    elif base_overlay is not None:
        inferred_base = dict(base_overlay)
        quadrant = _overlay_quadrant(inferred_base)
        has_border = True

    if inferred_base is None and not any(s["full_cands"] for s in samples):
        print(
            f"layout warning: zero streamer faces detected across {video_path.name}; "
            "using fullscreen_screen mode",
            file=sys.stderr,
        )

    # Pass 2: per-frame classification relative to locked quadrant & inferred_base
    def _classify_sample(sample: dict) -> None:
        frame = sample["frame"]
        fh, fw = frame.shape[:2]
        if sample["full_cands"] and (
            inferred_base is None or not _has_intact_overlay_border(frame, inferred_base)
        ):
            # Only classify as fullscreen_cam if no normal face in locked quadrant
            if quadrant is None or quadrant not in sample["region_map"]:
                best_f, best_c = max(sample["full_cands"], key=lambda it: it[0]["w"] * it[0]["h"])
                sample["state"] = "fullscreen_cam"
                sample["mode"] = "fullscreen_face"
                sample["overlay"] = None
                sample["face_box"] = {k: best_f[k] for k in ("x", "y", "w", "h")}
                sample["face_center"] = best_c
                sample["is_zoom"] = False
                return

        if inferred_base is not None:
            zbox = detect_zoom_facecam_box(
                frame,
                inferred_base,
                yunet_faces=sample["norm_dets"],
                base_face=base_face,
            )
            if zbox is not None:
                sample["state"] = "zoomed_corner_cam"
                sample["mode"] = "split_stack"
                sample["overlay"] = zbox
                sample["is_zoom"] = True
                picked = _pick_face_inside(sample["dets"], zbox, fw, fh)
                if picked is not None:
                    sample["face_box"] = {k: picked[0][k] for k in ("x", "y", "w", "h")}
                    sample["face_center"] = picked[1]
                return

            if quadrant is not None and quadrant in sample["region_map"]:
                nf, nc, _ = sample["region_map"][quadrant]
                sample["state"] = "corner_cam"
                sample["mode"] = "split_stack"
                sample["overlay"] = dict(inferred_base)
                sample["face_box"] = {k: nf[k] for k in ("x", "y", "w", "h")}
                sample["face_center"] = nc
                sample["is_zoom"] = False
                return

            # No face detected in locked quadrant this frame
            sample["state"] = "no_cam"
            sample["overlay"] = dict(inferred_base)
            sample["border_intact"] = _has_intact_overlay_border(frame, inferred_base)
            sample["mode"] = "split_stack" if sample["border_intact"] else "fullscreen_screen"
            return

        # No corner overlay at all
        if sample["full_cands"]:
            best_f, best_c = max(sample["full_cands"], key=lambda it: it[0]["w"] * it[0]["h"])
            sample["state"] = "fullscreen_cam"
            sample["mode"] = "fullscreen_face"
            sample["face_box"] = {k: best_f[k] for k in ("x", "y", "w", "h")}
            sample["face_center"] = best_c
        else:
            sample["state"] = "no_cam"
            sample["mode"] = "fullscreen_screen"

    for s in samples:
        _classify_sample(s)

    # 0.25s boundary refinement around state transitions
    if len(samples) >= 2:
        transition_midpoints: list[tuple[int, float]] = []
        for i in range(1, len(samples)):
            if samples[i]["state"] != samples[i - 1]["state"] or samples[i]["is_zoom"] != samples[i - 1]["is_zoom"]:
                dt = samples[i]["t"] - samples[i - 1]["t"]
                if dt >= 0.35:
                    transition_midpoints.append((i, (samples[i - 1]["t"] + samples[i]["t"]) / 2.0))
        if transition_midpoints:
            cap = cv2.VideoCapture(str(video_path))
            if cap.isOpened():
                inserted: list[tuple[int, dict]] = []
                for idx_after, mid_t in transition_midpoints:
                    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, mid_t) * 1000.0)
                    ok, fr = cap.read()
                    if not ok or fr is None:
                        continue
                    sm = _downscale_for_detect(fr, max_w=640)
                    fh, fw = sm.shape[:2]
                    dets = _collect_faces_detailed(sm)
                    norm_dets = []
                    seen_regions: dict[str, tuple[dict, tuple[float, float], float]] = {}
                    full_cands = []
                    for det in dets:
                        nf = _norm_box(det["x"], det["y"], det["w"], det["h"], fw, fh)
                        nf["score"] = float(det.get("score") or 0.55)
                        nc = (float(det["cx"]) / fw, (float(det["y"]) + float(det["h"]) * 0.56) / fh)
                        norm_dets.append({**nf, "cx": nc[0], "cy": nc[1]})
                        reg = classify_face_region(nf)
                        if is_overlay_face(nf) and reg in OVERLAY_REGIONS:
                            prev = seen_regions.get(reg)
                            if prev is None or (nf["w"] * nf["h"] > prev[0]["w"] * prev[0]["h"]):
                                seen_regions[reg] = (nf, nc, nf["score"])
                        elif reg == "fullscreen":
                            full_cands.append((nf, nc))
                    mid_sample = {
                        "t": min(duration, mid_t),
                        "frame": sm,
                        "dets": dets,
                        "norm_dets": norm_dets,
                        "region_map": seen_regions,
                        "full_cands": full_cands,
                        "state": "no_cam",
                        "mode": "fullscreen_screen",
                        "overlay": None,
                        "face_box": None,
                        "face_center": None,
                        "is_zoom": False,
                    }
                    _classify_sample(mid_sample)
                    inserted.append((idx_after, mid_sample))
                cap.release()
                if inserted:
                    samples.extend(item for _, item in inserted)
                    samples.sort(key=lambda s: s["t"])

    # 3-tap majority filter on frame state to suppress single-frame flicker
    states = [s["state"] for s in samples]
    if len(states) >= 3:
        for i in range(1, len(states) - 1):
            if states[i - 1] == states[i + 1] and states[i] != states[i - 1]:
                donor = samples[i - 1]
                samples[i]["state"] = donor["state"]
                samples[i]["mode"] = donor["mode"]
                samples[i]["is_zoom"] = donor["is_zoom"]
                samples[i]["overlay"] = dict(donor["overlay"]) if donor["overlay"] else None
                samples[i]["face_box"] = dict(donor["face_box"]) if donor["face_box"] else None
                samples[i]["face_center"] = donor["face_center"]

    # Hold locked base_overlay + last known face_center across brief head-turns (< 2.0s)
    last_known_fc: tuple[float, float] | None = None
    last_known_fb: dict | None = None
    for s in samples:
        if s["face_center"] is not None:
            last_known_fc = s["face_center"]
            last_known_fb = s["face_box"]
        elif s["state"] == "no_cam" and inferred_base is not None:
            if s.get("border_intact", True):
                s["mode"] = "split_stack"
                s["overlay"] = dict(inferred_base)
                if last_known_fc is not None:
                    s["face_center"] = last_known_fc
                    s["face_box"] = dict(last_known_fb) if last_known_fb else None

    # Group contiguous runs, splitting on state/mode change or significant overlay/face shift
    runs: list[dict] = []
    for idx, item in enumerate(samples):
        seg_start = 0.0 if idx == 0 else (samples[idx - 1]["t"] + item["t"]) / 2.0
        seg_end = duration if idx == len(samples) - 1 else (item["t"] + samples[idx + 1]["t"]) / 2.0
        cur_ov = item["overlay"]
        cur_fc = item["face_center"]
        same_run = bool(
            runs
            and runs[-1]["state"] == item["state"]
            and runs[-1]["mode"] == item["mode"]
        )
        if same_run and cur_ov is not None and runs[-1].get("ref_ov") is not None:
            ref = runs[-1]["ref_ov"]
            if (
                abs(float(cur_ov["w"]) - float(ref["w"])) > 0.07
                or abs(float(cur_ov["x"]) - float(ref["x"])) > 0.08
                or abs(float(cur_ov["y"]) - float(ref["y"])) > 0.08
            ):
                same_run = False
        if same_run and cur_fc is not None and runs[-1].get("ref_fc") is not None:
            rfc = runs[-1]["ref_fc"]
            if abs(cur_fc[0] - rfc[0]) > 0.08 or abs(cur_fc[1] - rfc[1]) > 0.08:
                same_run = False
        if same_run:
            runs[-1]["end"] = seg_end
            runs[-1]["items"].append(item)
        else:
            runs.append({
                "start": seg_start,
                "end": seg_end,
                "state": item["state"],
                "mode": item["mode"],
                "ref_ov": cur_ov,
                "ref_fc": cur_fc,
                "items": [item],
            })

    # Hysteresis: merge ultra-short runs (< min_segment_s; and brief no_cam < 2.0s into corner_cam only)
    merged_runs: list[dict] = []
    for run in runs:
        dur_r = run["end"] - run["start"]
        is_brief_nocam = (
            run["state"] == "no_cam"
            and inferred_base is not None
            and dur_r < 2.0
            and bool(merged_runs)
            and merged_runs[-1]["state"] == "corner_cam"
        )
        if merged_runs and (dur_r < min_segment_s or is_brief_nocam):
            merged_runs[-1]["end"] = run["end"]
            merged_runs[-1]["items"].extend(run["items"])
        else:
            merged_runs.append(run)
    if len(merged_runs) > 1:
        first_dur = merged_runs[0]["end"] - merged_runs[0]["start"]
        first_brief_nocam = (
            merged_runs[0]["state"] == "no_cam"
            and inferred_base is not None
            and first_dur < 2.0
            and merged_runs[1]["state"] == "corner_cam"
        )
        if first_dur < min_segment_s or first_brief_nocam:
            merged_runs[1]["start"] = 0.0
            merged_runs[1]["items"] = merged_runs[0]["items"] + merged_runs[1]["items"]
            merged_runs.pop(0)

    # Finalize segments with chat_box & precomputed bottom_crop
    segments: list[dict] = []
    prev_bottom_crop: tuple[int, int, int, int] | None = None
    src_type_l = (source_type or "").lower()

    for run in merged_runs:
        state = run["state"]
        matching_items = [it for it in run["items"] if it["state"] == state] or run["items"]
        ovs = [it["overlay"] for it in matching_items if it["overlay"] is not None]
        fcs = [it["face_center"] for it in matching_items if it["face_center"] is not None]
        fbs = [it["face_box"] for it in matching_items if it["face_box"] is not None]
        seg_frames = [it["frame"] for it in matching_items[::max(1, len(matching_items) // 5)]][:5]

        if state == "zoomed_corner_cam":
            zovs = [it["overlay"] for it in run["items"] if it["is_zoom"] and it["overlay"] is not None]
            seg_ov = _median_box(zovs) if zovs else (dict(inferred_base) if inferred_base else None)
            mode = "split_stack" if seg_ov is not None else "fullscreen_screen"
        elif state == "corner_cam":
            seg_ov = _median_box(ovs) if ovs else (dict(inferred_base) if inferred_base else None)
            mode = "split_stack" if seg_ov is not None else "fullscreen_screen"
        elif state == "fullscreen_cam":
            seg_ov = None
            mode = "fullscreen_face"
        else:
            # Sustained no_cam
            if inferred_base is not None and run["mode"] == "split_stack":
                seg_ov = dict(inferred_base)
                mode = "split_stack"
            else:
                seg_ov = None
                mode = "fullscreen_screen"

        if src_type_l in {"irl", "just_chatting"} and inferred_base is None and fcs:
            mode = "fullscreen_face"

        chat_box = detect_chat_column(seg_frames, seg_ov) if (mode == "split_stack" and seg_ov) else None
        bottom_crop = (
            compute_bottom_focus_crop(
                src_w,
                src_h,
                seg_ov,
                frames=seg_frames,
                chat_box=chat_box,
                prev_crop=prev_bottom_crop,
            )
            if (mode == "split_stack" and seg_ov)
            else None
        )
        if bottom_crop is not None:
            prev_bottom_crop = bottom_crop

        segments.append({
            "start": round(float(run["start"]), 3),
            "end": round(float(run["end"]), 3),
            "mode": mode,
            "state": state,
            "overlay": seg_ov,
            "is_zoom": bool(state == "zoomed_corner_cam" and seg_ov is not None),
            "face_box": _median_box(fbs) if fbs else None,
            "face_center": _median_point(fcs),
            "chat_box": chat_box,
            "bottom_crop": bottom_crop,
            "frames": seg_frames,
        })

    has_facecam = inferred_base is not None or any(
        seg["mode"] == "split_stack" for seg in segments
    )
    return {
        "has_facecam": has_facecam,
        "base_overlay": inferred_base,
        "quadrant": quadrant,
        "has_border": has_border,
        "segments": segments,
    }


def compute_bottom_crop(
    width: int,
    height: int,
    overlay: dict | None,
    frame: np.ndarray | None = None,
) -> tuple[int, int, int, int]:
    """Compute the clean screen/gameplay region excluding the webcam and any aligned chat column."""
    if not overlay:
        return (0, 0, width, height)
    fx = max(0, min(int(round(float(overlay["x"]) * width)), width - 2))
    fy = max(0, min(int(round(float(overlay["y"]) * height)), height - 2))
    fw = max(2, min(int(round(float(overlay["w"]) * width)), width - fx))
    fh = max(2, min(int(round(float(overlay["h"]) * height)), height - fy))
    cx = fx + fw / 2.0
    cy = fy + fh / 2.0

    # Exclude the entire vertical column containing the corner webcam (which also strips
    # any Twitch chat stacked directly above/below the webcam).
    if cx >= 0.60 * width:
        x, y, w, h = 0, 0, fx, height
    elif cx <= 0.40 * width:
        right = fx + fw
        x, y, w, h = right, 0, width - right, height
    elif cy <= 0.40 * height:
        bottom = fy + fh
        x, y, w, h = 0, bottom, width, height - bottom
    else:
        right = fx + fw
        bottom = fy + fh
        options = (
            (0, 0, fx, height),
            (right, 0, width - right, height),
            (0, 0, width, fy),
            (0, bottom, width, height - bottom),
        )
        x, y, w, h = max(options, key=lambda box: max(0, box[2]) * max(0, box[3]))

    if w < 2 or h < 2 or (w * h) < (0.20 * width * height):
        return (0, 0, width, height)

    # Ensure even dimensions inside frame bounds
    w = max(2, min(w - (w % 2), width - (width % 2)))
    h = max(2, min(h - (h % 2), height - (height % 2)))
    x = max(0, min(x - (x % 2), width - w))
    y = max(0, min(y - (y % 2), height - h))
    return (x, y, w, h)


def audit_clip_framing(
    clip_path: Path,
    clip_layout: dict | None = None,
    samples: int = 10,
) -> dict:
    """Advisory post-export framing audit on a rendered 1080x1920 vertical clip.

    Checks top-panel face presence & chin/headroom safety, bottom-panel webcam bleed,
    and unintended black divider bars on fullscreen segments.
    Returns ``{"ok": bool, "warnings": list[str], "metrics": dict}``.
    """
    clip_path = Path(clip_path)
    warnings: list[str] = []
    metrics: dict = {
        "samples_checked": 0,
        "split_samples": 0,
        "fullscreen_samples": 0,
        "top_face_ratio": 0.0,
        "mean_eye_y_ratio": None,
        "chin_clip_count": 0,
        "bottom_face_bleed_count": 0,
        "fullscreen_seam_count": 0,
    }
    if not clip_path.exists():
        return {"ok": False, "warnings": [f"clip file not found: {clip_path}"], "metrics": metrics}

    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        return {"ok": False, "warnings": [f"unable to open clip: {clip_path.name}"], "metrics": metrics}

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0) or 30.0
    duration = frame_count / fps if frame_count > 0 else _probe_video_duration(clip_path)
    n_samples = max(1, int(samples))
    stamps = (
        [duration * (i + 0.5) / n_samples for i in range(n_samples)]
        if duration > 0.0
        else [0.0]
    )

    segments = (clip_layout or {}).get("segments") or []

    def _mode_at(t: float) -> str | None:
        for seg in segments:
            if float(seg.get("start", 0.0)) <= t <= float(seg.get("end", 0.0)) + 0.05:
                return seg.get("mode")
        return None

    top_face_hits = 0
    eye_y_ratios: list[float] = []
    chin_clips = 0
    bot_bleeds = 0
    full_seams = 0
    split_count = 0
    full_count = 0
    checked = 0

    try:
        for stamp in stamps:
            cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, stamp) * 1000.0)
            ok, frame = cap.read()
            if not ok or frame is None:
                continue
            h, w = frame.shape[:2]
            if h < 400 or w < 200:
                continue
            checked += 1
            seam_y = int(round(768.0 * h / 1920.0))
            # Check outer edges of seam band (away from centered captions at y=722)
            edge_w = max(24, int(round(0.18 * w)))
            seam_l = frame[max(0, seam_y - 3) : min(h, seam_y + 4), 0:edge_w]
            seam_r = frame[max(0, seam_y - 3) : min(h, seam_y + 4), w - edge_w : w]
            seam_band = np.concatenate([seam_l, seam_r], axis=1) if (seam_l.size and seam_r.size) else frame[max(0, seam_y - 3) : min(h, seam_y + 4), :]
            above_band = frame[max(0, seam_y - 18) : max(1, seam_y - 8), :]
            below_band = frame[min(h - 1, seam_y + 8) : min(h, seam_y + 18), :]
            seam_is_black = (
                seam_band.size > 0
                and float(seam_band.mean()) < 10.0
                and float(seam_band.std()) < 5.0
                and (
                    (above_band.size > 0 and float(above_band.mean()) > 18.0)
                    or (below_band.size > 0 and float(below_band.mean()) > 18.0)
                )
            )

            mode = _mode_at(stamp)
            if mode is None:
                mode = "split_stack" if seam_is_black else "fullscreen_screen"

            if mode == "split_stack":
                split_count += 1
                top_panel = frame[0:seam_y, :]
                bot_panel = frame[min(h - 1, seam_y + 6) : h, :]
                top_dets = detect_faces_yunet(top_panel, score_threshold=0.45)
                if top_dets:
                    top_face_hits += 1
                    best = max(top_dets, key=lambda d: int(d["w"]) * int(d["h"]))
                    eye_y_ratios.append(float(best["y"] + best["h"] * 0.38) / max(1, seam_y))
                    if best["y"] + best["h"] >= seam_y - 4 or best["y"] <= 2:
                        chin_clips += 1
                bot_dets = detect_faces_yunet(bot_panel, score_threshold=0.60)
                if bot_dets:
                    # Flag face bleed near outer left/right/top edges of bottom panel
                    bh_p, bw_p = bot_panel.shape[:2]
                    for bd in bot_dets:
                        bcx_n = (bd["x"] + bd["w"] / 2.0) / max(1, bw_p)
                        bcy_n = (bd["y"] + bd["h"] / 2.0) / max(1, bh_p)
                        if bcx_n <= 0.22 or bcx_n >= 0.78 or bcy_n <= 0.22:
                            bot_bleeds += 1
                            break
            else:
                full_count += 1
                if seam_is_black:
                    full_seams += 1
    finally:
        cap.release()

    metrics["samples_checked"] = checked
    metrics["split_samples"] = split_count
    metrics["fullscreen_samples"] = full_count
    metrics["top_face_ratio"] = round(top_face_hits / float(split_count), 3) if split_count else 0.0
    metrics["mean_eye_y_ratio"] = round(float(np.mean(eye_y_ratios)), 3) if eye_y_ratios else None
    metrics["chin_clip_count"] = chin_clips
    metrics["bottom_face_bleed_count"] = bot_bleeds
    metrics["fullscreen_seam_count"] = full_seams

    if checked == 0:
        warnings.append("no decodable frames found during framing audit")
    if split_count >= 3 and top_face_hits == 0 and (clip_layout or {}).get("has_facecam"):
        warnings.append("top panel lost streamer face across all sampled split_stack frames")
    if chin_clips >= max(2, (split_count + 1) // 2) and split_count > 0:
        warnings.append(f"top panel chin/head clipping detected in {chin_clips}/{split_count} split frames")
    if bot_bleeds > 0:
        warnings.append(f"possible webcam face bleed detected in bottom panel ({bot_bleeds}/{split_count} split frames)")
    if full_seams > 0:
        warnings.append(f"black divider bar detected on fullscreen segment ({full_seams}/{full_count} frames)")

    return {
        "ok": len(warnings) == 0,
        "warnings": warnings,
        "metrics": metrics,
    }
