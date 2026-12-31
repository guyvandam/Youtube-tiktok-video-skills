import json
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
from PIL import ImageFont

from tools.audio_energy import annotate_scream_captions
from tools.captions import CAPTION_FONT, FILL_CAPTION_Y, STACK_CAPTION_Y, write_ass_captions
from tools.hook_card import render_hook_card
from tools.layout import (
    _detect_faces,
    analyze_clip_layout,
    compute_bottom_crop,
    compute_bottom_focus_crop,
    detect_facecam_timeline,
    detect_faces_yunet,
    detect_zoom_facecam_box,
    trim_overlay_box,
)

CHAT_CROP_FRACTION = 0.12
STACK_TOP = 768
STACK_BOTTOM = 1152
TITLE_FONT = Path(r"C:\Windows\Fonts\impact.ttf")
TITLE_SIZE = 76
TITLE_COLOR = "0xF4EFE4"
AMBER = "0xF0B429"


def _escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def _filter_path(path: Path) -> str:
    return str(Path(path).resolve()).replace("\\", "/").replace(":", "\\\\:")


def _write_drawtext_file(path: Path, text: str) -> Path:
    path = Path(path)
    path.write_text(str(text or ""), encoding="utf-8")
    return path


def _even(value: int) -> int:
    value = int(value)
    return value if value % 2 == 0 else value - 1


def _video_size(path: Path) -> tuple[int, int]:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=p=0", str(path),
        ],
        text=True,
    )
    width, height = raw.strip().split(",")[:2]
    return int(width), int(height)


def _video_duration(path: Path) -> float:
    try:
        raw = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "csv=p=0", str(path),
            ],
            text=True,
        )
        return max(0.0, float(raw.strip().splitlines()[0]))
    except Exception:
        return 0.0


def _validate_caption_timestamps(caption_lines: list[dict], clip_duration: float) -> None:
    """Guard against accidentally passing un-offset source timestamps to export_vertical."""
    if not caption_lines or clip_duration <= 0.0:
        return
    starts = [
        float(line.get("start") or 0.0)
        for line in caption_lines
        if str(line.get("text") or "").strip() or (line.get("words") or [])
    ]
    if starts and min(starts) >= clip_duration:
        raise ValueError(
            f"Caption timestamps start at {min(starts):.2f}s which exceeds clip duration "
            f"{clip_duration:.2f}s. Convert captions to clip-local time before export."
        )


def _clamp_box(x: int, y: int, w: int, h: int, width: int, height: int) -> tuple[int, int, int, int]:
    w = max(2, min(_even(w), _even(width)))
    h = max(2, min(_even(h), _even(height)))
    x = max(0, min(_even(x), width - w))
    y = max(0, min(_even(y), height - h))
    return x, y, w, h


def _remap_facecam(facecam: dict | None, left: int, crop_w: int, src_w: int) -> dict | None:
    if not facecam:
        return None
    x = (float(facecam["x"]) * src_w - left) / crop_w
    w = float(facecam["w"]) * src_w / crop_w
    y = float(facecam["y"])
    h = float(facecam["h"])
    x2 = min(1.0, max(0.0, x + w))
    x = min(1.0, max(0.0, x))
    w = max(0.0, x2 - x)
    if w <= 0 or h <= 0:
        return None
    return {"x": x, "y": y, "w": w, "h": h}


def _cover_crop_filter(width: int = 1080, height: int = 1920) -> str:
    return (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height}"
    )


def _face_window(width: int, height: int, facecam: dict | None) -> tuple[int, int, int, int]:
    if width / height > 9 / 16:
        crop_h = height
        crop_w = int(round(height * 9 / 16))
    else:
        crop_w = width
        crop_h = int(round(width * 16 / 9))
    crop_w = max(2, min(_even(crop_w), _even(width)))
    crop_h = max(2, min(_even(crop_h), _even(height)))
    if facecam:
        cx = (float(facecam["x"]) + float(facecam["w"]) / 2) * width
        cy = (float(facecam["y"]) + float(facecam["h"]) / 2) * height
    else:
        cx, cy = width / 2, height / 2
    x = int(round(cx - crop_w / 2))
    y = int(round(cy - crop_h / 2))
    return _clamp_box(x, y, crop_w, crop_h, width, height)


def _facecam_box(width: int, height: int, facecam: dict) -> tuple[int, int, int, int]:
    return _clamp_box(
        int(float(facecam["x"]) * width),
        int(float(facecam["y"]) * height),
        int(float(facecam["w"]) * width),
        int(float(facecam["h"]) * height),
        width,
        height,
    )


def _gameplay_crop_box(
    width: int, height: int, facecam: dict
) -> tuple[int, int, int, int] | None:
    fx, fy, fw, fh = _facecam_box(width, height, facecam)
    cx = fx + fw / 2
    cy = fy + fh / 2
    if cx >= 0.60 * width:
        rect = (0, 0, fx, height)
    elif cx <= 0.40 * width:
        right = fx + fw
        rect = (right, 0, width - right, height)
    elif cy <= 0.40 * height:
        bottom = fy + fh
        rect = (0, bottom, width, height - bottom)
    else:
        right = fx + fw
        bottom = fy + fh
        options = (
            (0, 0, fx, height),
            (right, 0, width - right, height),
            (0, 0, width, fy),
            (0, bottom, width, height - bottom),
        )
        rect = max(options, key=lambda box: max(0, box[2]) * max(0, box[3]))
    x, y, w, h = rect
    if w < 2 or h < 2 or (w * h) < (0.20 * width * height):
        return None
    return _clamp_box(x, y, w, h, width, height)


def _sample_bgr(src: Path):
    capture = cv2.VideoCapture(str(src))
    if not capture.isOpened():
        return None
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    if frame_count > 2:
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_count // 2)
    ok, frame = capture.read()
    capture.release()
    if not ok or frame is None:
        return None
    return frame


def _cover_crop_box(
    src_w: int,
    src_h: int,
    target_w: int,
    target_h: int,
    cx: float,
    cy: float,
    origin_x: int = 0,
    origin_y: int = 0,
) -> tuple[int, int, int, int]:
    target_aspect = target_w / target_h
    src_aspect = src_w / src_h if src_h else target_aspect
    if src_aspect > target_aspect:
        crop_h = src_h
        crop_w = int(round(src_h * target_aspect))
    else:
        crop_w = src_w
        crop_h = int(round(src_w / target_aspect))
    crop_w = max(2, min(_even(crop_w), _even(src_w)))
    crop_h = max(2, min(_even(crop_h), _even(src_h)))
    x = int(round(cx - crop_w / 2))
    y = int(round(cy - crop_h / 2))
    x = max(origin_x, min(x, origin_x + src_w - crop_w))
    y = max(origin_y, min(y, origin_y + src_h - crop_h))
    return _clamp_box(x, y, crop_w, crop_h, origin_x + src_w, origin_y + src_h)


def _camera_center(frame, box: tuple[int, int, int, int]) -> tuple[float, float]:
    x, y, w, h = box
    if frame is None:
        return x + w / 2.0, y + h / 2.0
    roi = frame[y : y + h, x : x + w]
    if roi.size == 0:
        return x + w / 2.0, y + h / 2.0
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    faces = _detect_faces(gray, min_size=20, scale_factor=1.05, min_neighbors=3)
    if not faces:
        return x + w / 2.0, y + h / 2.0
    fx, fy, fw, fh = max(faces, key=lambda item: int(item[2]) * int(item[3]))
    return x + fx + fw / 2.0, y + fy + fh / 2.0


def _sample_bgrs(src: Path, count: int = 5) -> list:
    capture = cv2.VideoCapture(str(src))
    if not capture.isOpened():
        return []
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    frames = []
    if frame_count > 2:
        for index in range(max(1, count)):
            pos = int(frame_count * (index + 0.5) / max(1, count))
            capture.set(cv2.CAP_PROP_POS_FRAMES, pos)
            ok, frame = capture.read()
            if ok and frame is not None:
                frames.append(frame)
    else:
        ok, frame = capture.read()
        if ok and frame is not None:
            frames.append(frame)
    capture.release()
    return frames


def _camera_center_multi(
    frames: list,
    box: tuple[int, int, int, int],
    src_w: int = 0,
    src_h: int = 0,
) -> tuple[float, float]:
    x, y, w, h = box
    cxs = []
    cys = []
    for frame in frames or []:
        if frame is None:
            continue
        fh, fw = frame.shape[:2]
        sx = (float(fw) / src_w) if (src_w > 0 and fw > 0) else 1.0
        sy = (float(fh) / src_h) if (src_h > 0 and fh > 0) else 1.0
        rx = max(0, min(int(round(x * sx)), max(0, fw - 2)))
        ry = max(0, min(int(round(y * sy)), max(0, fh - 2)))
        rw = max(2, min(int(round(w * sx)), fw - rx))
        rh = max(2, min(int(round(h * sy)), fh - ry))
        roi = frame[ry : ry + rh, rx : rx + rw]
        if roi.size == 0:
            continue
        yunet_dets = detect_faces_yunet(roi, score_threshold=0.48)
        if yunet_dets:
            best = max(yunet_dets, key=lambda item: int(item["w"]) * int(item["h"]))
            cxs.append((rx + float(best["cx"])) / sx)
            cys.append((ry + float(best["cy"])) / sy)
            continue
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        faces = _detect_faces(gray, min_size=20, scale_factor=1.05, min_neighbors=3)
        if not faces:
            continue
        fx, fy, ffw, ffh = max(faces, key=lambda item: int(item[2]) * int(item[3]))
        cxs.append((rx + fx + ffw / 2.0) / sx)
        cys.append((ry + fy + ffh * 0.50) / sy)
    if not cxs:
        return x + w / 2.0, y + h / 2.0
    cxs.sort()
    cys.sort()
    return cxs[len(cxs) // 2], cys[len(cys) // 2]


def _stack_crops(
    width: int,
    height: int,
    facecam: dict,
    frame,
    frames: list | None = None,
    face_center: tuple[float, float] | None = None,
    face_box: dict | None = None,
    verified_overlay: bool = False,
    chat_box: dict | None = None,
    bottom_crop: tuple[int, int, int, int] | None = None,
) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int]]:
    active_cam = facecam
    if not verified_overlay and frame is not None:
        refined = trim_overlay_box(frame, facecam)
        if refined is not None:
            # Always verify any face detected in the original box still fits inside refined
            fx0, fy0, fw0, fh0 = _facecam_box(frame.shape[1], frame.shape[0], facecam)
            roi0 = frame[fy0 : fy0 + fh0, fx0 : fx0 + fw0]
            dets = detect_faces_yunet(roi0, score_threshold=0.48) if roi0.size else []
            if dets:
                best = max(dets, key=lambda d: int(d["w"]) * int(d["h"]))
                n_fx1 = (fx0 + best["x"]) / float(frame.shape[1])
                n_fx2 = (fx0 + best["x"] + best["w"]) / float(frame.shape[1])
                n_fy1 = (fy0 + best["y"]) / float(frame.shape[0])
                n_fy2 = (fy0 + best["y"] + best["h"]) / float(frame.shape[0])
                if (
                    refined["x"] <= n_fx1
                    and refined["x"] + refined["w"] >= n_fx2 + 0.01
                    and refined["y"] <= n_fy1
                    and refined["y"] + refined["h"] >= n_fy2 + 0.01
                ):
                    active_cam = refined
            elif face_center is not None:
                fcx_n, fcy_n = float(face_center[0]), float(face_center[1])
                if (
                    refined["x"] + 0.04 <= fcx_n <= refined["x"] + refined["w"] - 0.05
                    and refined["y"] + 0.04 <= fcy_n <= refined["y"] + refined["h"] - 0.05
                ):
                    active_cam = refined
            else:
                active_cam = refined
    fx, fy, fw, fh = _facecam_box(width, height, active_cam)
    # Apply a tiny interior safety inset on inner facecam edges so 2-4px border/chat slivers never bleed in
    inset = 2 if (fw >= 64 and fh >= 64) else 0
    if inset:
        if fx > 0:
            fx += inset
            fw -= inset
        if fx + fw < width:
            fw -= inset
        if fy > 0:
            fy += inset
            fh -= inset
        if fy + fh < height:
            fh -= inset
    cam_rect = _clamp_box(fx, fy, fw, fh, width, height)
    sampled = frames or ([frame] if frame is not None else [])

    # Resolve chin-safe face bbox & center inside cam_rect
    fb_px: tuple[float, float, float, float] | None = None
    if face_box is not None:
        fb_px = (
            float(face_box["x"]) * width,
            float(face_box["y"]) * height,
            float(face_box["w"]) * width,
            float(face_box["h"]) * height,
        )
    elif sampled:
        for fr in sampled:
            if fr is None:
                continue
            fr_h, fr_w = fr.shape[:2]
            sx = float(fr_w) / width if width > 0 else 1.0
            sy = float(fr_h) / height if height > 0 else 1.0
            rx = max(0, min(int(round(cam_rect[0] * sx)), max(0, fr_w - 2)))
            ry = max(0, min(int(round(cam_rect[1] * sy)), max(0, fr_h - 2)))
            rw = max(2, min(int(round(cam_rect[2] * sx)), fr_w - rx))
            rh = max(2, min(int(round(cam_rect[3] * sy)), fr_h - ry))
            roi = fr[ry : ry + rh, rx : rx + rw]
            if roi.size == 0:
                continue
            dets = detect_faces_yunet(roi, score_threshold=0.48)
            if dets:
                best = max(dets, key=lambda d: int(d["w"]) * int(d["h"]))
                fb_px = (
                    (rx + float(best["x"])) / sx,
                    (ry + float(best["y"])) / sy,
                    float(best["w"]) / sx,
                    float(best["h"]) / sy,
                )
                break

    if fb_px is not None:
        bfx, bfy, bfw, bfh = fb_px
        cam_cx = bfx + bfw / 2.0
        cam_cy = bfy + bfh * 0.56
        if face_center is not None:
            fcx = float(face_center[0]) * width
            if cam_rect[0] <= fcx <= cam_rect[0] + cam_rect[2]:
                cam_cx = fcx
    elif face_center is not None:
        fcx = float(face_center[0]) * width
        fcy = float(face_center[1]) * height
        if (
            cam_rect[0] <= fcx <= cam_rect[0] + cam_rect[2]
            and cam_rect[1] <= fcy <= cam_rect[1] + cam_rect[3]
        ):
            cam_cx, cam_cy = fcx, fcy
        else:
            cam_cx, cam_cy = _camera_center_multi(sampled, cam_rect, src_w=width, src_h=height)
    else:
        cam_cx, cam_cy = _camera_center_multi(sampled, cam_rect, src_w=width, src_h=height)

    # Base 1.0x cover crop inside cam_rect
    face_crop = _cover_crop_box(
        cam_rect[2],
        cam_rect[3],
        1080,
        STACK_TOP,
        cam_cx,
        cam_cy,
        origin_x=cam_rect[0],
        origin_y=cam_rect[1],
    )

    # Gentle bounded sub-crop zoom (1.0x-1.35x) inside wide/off-center webcams + chin/headroom safety
    if fb_px is not None:
        bfx, bfy, bfw, bfh = fb_px
        req_y1 = max(float(cam_rect[1]), bfy - 0.30 * bfh)
        req_y2 = min(float(cam_rect[1] + cam_rect[3]), bfy + 1.25 * bfh)
        req_h = max(2.0, req_y2 - req_y1)
        req_x1 = max(float(cam_rect[0]), bfx - 0.35 * bfw)
        req_x2 = min(float(cam_rect[0] + cam_rect[2]), bfx + 1.35 * bfw)
        req_w = max(2.0, req_x2 - req_x1)

        fcx0, fcy0, fcw0, fch0 = face_crop
        if bfw < 0.35 * cam_rect[2] and cam_rect[2] >= 96 and cam_rect[3] >= 64:
            # Compute bounded zoom up to 1.35x that still comfortably contains full head + chin
            target_zoom = min(1.35, max(1.0, (0.35 * cam_rect[2]) / max(bfw, 1.0)))
            max_z_h = fch0 / max(req_h, 1.0)
            max_z_w = fcw0 / max(req_w, 1.0)
            zoom = min(target_zoom, max(1.0, min(max_z_h, max_z_w)))
            if zoom > 1.04:
                zw = max(2, min(_even(int(round(fcw0 / zoom))), _even(cam_rect[2])))
                zh = max(2, min(_even(int(round(fch0 / zoom))), _even(cam_rect[3])))
                zx = int(round(cam_cx - zw / 2.0))
                zy = int(round(cam_cy - zh / 2.0))
                zx = max(cam_rect[0], min(zx, cam_rect[0] + cam_rect[2] - zw))
                zy = max(cam_rect[1], min(zy, cam_rect[1] + cam_rect[3] - zh))
                face_crop = _clamp_box(zx, zy, zw, zh, cam_rect[0] + cam_rect[2], cam_rect[1] + cam_rect[3])

        # Enforce head + chin containment [fy - 0.30*fh, fy + 1.25*fh] by shifting crop within cam_rect
        fcx0, fcy0, fcw0, fch0 = face_crop
        new_y = fcy0
        if req_y2 > new_y + fch0:
            new_y = int(round(req_y2 - fch0))
        if req_y1 < new_y:
            new_y = int(round(req_y1))
        new_y = max(cam_rect[1], min(new_y, cam_rect[1] + cam_rect[3] - fch0))
        face_crop = _clamp_box(fcx0, new_y, fcw0, fch0, cam_rect[0] + cam_rect[2], cam_rect[1] + cam_rect[3])

    if bottom_crop is not None:
        game_crop = _clamp_box(bottom_crop[0], bottom_crop[1], bottom_crop[2], bottom_crop[3], width, height)
    else:
        game_crop = compute_bottom_focus_crop(
            width,
            height,
            active_cam,
            frames=sampled if sampled else None,
            chat_box=chat_box,
        )
    return face_crop, game_crop


def _segment_mode(seg: dict) -> str:
    mode = seg.get("mode")
    if mode in {"split_stack", "fullscreen_face", "fullscreen_screen"}:
        return mode
    state = seg.get("state")
    if state == "fullscreen_cam":
        return "fullscreen_face"
    if state == "no_cam" and not seg.get("overlay"):
        return "fullscreen_screen"
    return "split_stack"


def _dynamic_layout_filter(
    src: Path,
    width: int,
    height: int,
    facecam: dict | None,
    timeline: list[dict] | None = None,
) -> tuple[str | None, dict | None, bool]:
    """Build a per-segment mixed-mode filtergraph supporting split_stack, fullscreen_face, and fullscreen_screen.

    Draws the black divider bar strictly inside ``split_stack`` branches (never on
    ``fullscreen_face`` or ``fullscreen_screen``). Returns ``(filter_complex, effective_facecam, draws_own_seam)``.
    """
    if timeline is None:
        analysis = analyze_clip_layout(src, base_overlay=facecam)
        timeline = analysis.get("segments") or []
    if not timeline and facecam:
        timeline = detect_facecam_timeline(src, facecam)
    if not timeline:
        return None, facecam, False

    modes = [_segment_mode(seg) for seg in timeline]
    has_mixed_modes = len(set(modes)) > 1
    has_fullscreen = any(m != "split_stack" for m in modes)

    # Resolve per-segment crop descriptors with 10% / 1.5s deadband smoothing on split_stack
    resolved: list[dict] = []
    prev_split_face: tuple[int, int, int, int] | None = None
    prev_split_game: tuple[int, int, int, int] | None = None
    prev_split_zoom: bool | None = None

    for seg, mode in zip(timeline, modes):
        seg_frames = seg.get("frames") or []
        mid_frame = seg_frames[len(seg_frames) // 2] if seg_frames else None
        seg_ov = seg.get("overlay") or facecam
        seg_fc = seg.get("face_center")
        seg_fb = seg.get("face_box")
        seg_chat = seg.get("chat_box")
        seg_bot = seg.get("bottom_crop")
        seg_dur = float(seg.get("end", 0.0)) - float(seg.get("start", 0.0))

        if mode == "split_stack" and seg_ov is not None:
            face_crop, game_crop = _stack_crops(
                width,
                height,
                seg_ov,
                mid_frame,
                frames=seg_frames,
                face_center=seg_fc,
                face_box=seg_fb,
                verified_overlay=True,
                chat_box=seg_chat,
                bottom_crop=seg_bot,
            )
            is_z = bool(seg.get("is_zoom"))
            # 10% / 1.5s deadband smoothing for rock-steady framing across minor head sway
            if prev_split_face is not None and prev_split_zoom == is_z:
                pfx, pfy, pfw, pfh = prev_split_face
                fx, fy, fw, fh = face_crop
                pcx, pcy = pfx + pfw / 2.0, pfy + pfh / 2.0
                fcx, fcy = fx + fw / 2.0, fy + fh / 2.0
                small_face_shift = (
                    abs(fcx - pcx) <= 0.10 * max(1, pfw)
                    and abs(fcy - pcy) <= 0.10 * max(1, pfh)
                    and abs(fw - pfw) <= 0.10 * max(1, pfw)
                )
                if small_face_shift or (seg_dur < 1.5 and abs(fcx - pcx) <= 0.20 * max(1, pfw)):
                    face_crop = prev_split_face
                if prev_split_game is not None:
                    pgx, pgy, pgw, pgh = prev_split_game
                    gx, gy, gw, gh = game_crop
                    if (
                        abs((gx + gw / 2.0) - (pgx + pgw / 2.0)) <= 0.06 * width
                        and abs((gy + gh / 2.0) - (pgy + pgh / 2.0)) <= 0.06 * height
                        and abs(gw - pgw) <= 0.06 * width
                    ):
                        game_crop = prev_split_game
            prev_split_face = face_crop
            prev_split_game = game_crop
            prev_split_zoom = is_z
            resolved.append({"mode": "split_stack", "face_crop": face_crop, "game_crop": game_crop})
        elif mode == "fullscreen_face":
            face_ref = seg_fb
            if face_ref is None and seg_fc is not None:
                face_ref = {"x": max(0.0, seg_fc[0] - 0.15), "y": max(0.0, seg_fc[1] - 0.20), "w": 0.30, "h": 0.40}
            fw_box = _face_window(width, height, face_ref)
            resolved.append({"mode": "fullscreen_face", "full_crop": fw_box})
        else:
            resolved.append({"mode": "fullscreen_screen"})

    # Single-segment fast-path: if 1 segment and it's split_stack with no special precomputed crop,
    # we still build the clean 1-segment filter so verified_overlay / bottom_crop / chin-safe framing
    # are ALWAYS honored consistently between export_vertical and export_clean_frame!
    if len(timeline) == 1:
        r0 = resolved[0]
        if r0["mode"] == "split_stack":
            fx, fy, fw, fh = r0["face_crop"]
            gx, gy, gw, gh = r0["game_crop"]
            fc = (
                "[0:v]setpts=PTS-STARTPTS,fps=60,split[f0][g0];"
                f"[f0]crop={fw}:{fh}:{fx}:{fy},scale=1080:{STACK_TOP},setsar=1[t0];"
                f"[g0]crop={gw}:{gh}:{gx}:{gy},scale=1080:{STACK_BOTTOM},setsar=1[b0];"
                f"[t0][b0]vstack,drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill[stacked]"
            )
            return fc, (timeline[0].get("overlay") or facecam), True
        if r0["mode"] == "fullscreen_face":
            x, y, w, h = r0["full_crop"]
            fc = f"[0:v]setpts=PTS-STARTPTS,fps=60,crop={w}:{h}:{x}:{y},{_cover_crop_filter()},setsar=1[stacked]"
            return fc, facecam, True
        fc = f"[0:v]setpts=PTS-STARTPTS,fps=60,{_cover_crop_filter()},setsar=1[stacked]"
        return fc, facecam, True

    # If every segment resolves to identical mode & crop, emit single-branch filter (no trim/concat)
    sig_list = [
        (r["mode"], r.get("face_crop"), r.get("game_crop"), r.get("full_crop"))
        for r in resolved
    ]
    if len(set(sig_list)) <= 1 and not has_mixed_modes and not has_fullscreen:
        r0 = resolved[0]
        fx, fy, fw, fh = r0["face_crop"]
        gx, gy, gw, gh = r0["game_crop"]
        fc = (
            "[0:v]setpts=PTS-STARTPTS,fps=60,split[f0][g0];"
            f"[f0]crop={fw}:{fh}:{fx}:{fy},scale=1080:{STACK_TOP},setsar=1[t0];"
            f"[g0]crop={gw}:{gh}:{gx}:{gy},scale=1080:{STACK_BOTTOM},setsar=1[b0];"
            f"[t0][b0]vstack,drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill[stacked]"
        )
        return fc, (timeline[0].get("overlay") or facecam), True

    n = len(timeline)
    split_labels = "".join(f"[segsrc{i}]" for i in range(n))
    parts: list[str] = [f"[0:v]setpts=PTS-STARTPTS,fps=60,split={n}{split_labels}"]
    concat_labels: list[str] = []
    for idx, (seg, res) in enumerate(zip(timeline, resolved)):
        if idx == n - 1:
            trim_expr = f"trim=start={seg['start']:.3f},setpts=PTS-STARTPTS"
        else:
            trim_expr = f"trim=start={seg['start']:.3f}:end={seg['end']:.3f},setpts=PTS-STARTPTS"
        mode = res["mode"]
        if mode == "split_stack":
            fx, fy, fw, fh = res["face_crop"]
            gx, gy, gw, gh = res["game_crop"]
            parts.append(f"[segsrc{idx}]{trim_expr},split[f{idx}][g{idx}]")
            parts.append(f"[f{idx}]crop={fw}:{fh}:{fx}:{fy},scale=1080:{STACK_TOP},setsar=1[t{idx}]")
            parts.append(f"[g{idx}]crop={gw}:{gh}:{gx}:{gy},scale=1080:{STACK_BOTTOM},setsar=1[b{idx}]")
            parts.append(
                f"[t{idx}][b{idx}]vstack,drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill[seg{idx}]"
            )
        elif mode == "fullscreen_face":
            x, y, w, h = res["full_crop"]
            parts.append(
                f"[segsrc{idx}]{trim_expr},crop={w}:{h}:{x}:{y},{_cover_crop_filter()},setsar=1[seg{idx}]"
            )
        else:
            parts.append(
                f"[segsrc{idx}]{trim_expr},{_cover_crop_filter()},setsar=1[seg{idx}]"
            )
        concat_labels.append(f"[seg{idx}]")
    parts.append(f"{''.join(concat_labels)}concat=n={n}:v=1:a=0[stacked]")
    return ";".join(parts), facecam, True


def _dynamic_stack_filter(
    src: Path,
    width: int,
    height: int,
    facecam: dict,
    timeline: list[dict] | None = None,
) -> tuple[str | None, dict]:
    """Backward-compatible wrapper around ``_dynamic_layout_filter``."""
    fc, eff_cam, _ = _dynamic_layout_filter(src, width, height, facecam, timeline=timeline)
    return fc, (eff_cam or facecam)


def _layout_filter(
    layout: str,
    width: int,
    height: int,
    facecam: dict | None,
    face_crop: tuple[int, int, int, int] | None = None,
    game_crop: tuple[int, int, int, int] | None = None,
) -> str:
    if layout == "gameplay_stack" and face_crop and game_crop:
        fx, fy, fw, fh = face_crop
        gx, gy, gw, gh = game_crop
        return (
            "split[face][game];"
            f"[face]crop={fw}:{fh}:{fx}:{fy},scale=1080:{STACK_TOP},setsar=1[top];"
            f"[game]crop={gw}:{gh}:{gx}:{gy},scale=1080:{STACK_BOTTOM},setsar=1[bot];"
            "[top][bot]vstack,fps=60"
        )
    if layout == "gameplay_stack" and facecam:
        face_crop, game_crop = _stack_crops(width, height, facecam, None)
        return _layout_filter(layout, width, height, facecam, face_crop, game_crop)
    if layout == "chat_face":
        x, y, w, h = _face_window(width, height, facecam)
        return f"crop={w}:{h}:{x}:{y},{_cover_crop_filter()},fps=60"
    if layout == "irl_fill" and facecam:
        x, y, w, h = _face_window(width, height, facecam)
        return f"crop={w}:{h}:{x}:{y},{_cover_crop_filter()},fps=60"
    return f"{_cover_crop_filter()},fps=60"


def _prepare_layout_filter(
    src: Path,
    layout: str,
    facecam: dict | None = None,
    keep_chat: bool = False,
) -> tuple[str, str]:
    src_w, src_h = _video_size(src)
    width, height = src_w, src_h
    prefix = ""
    if layout == "gameplay_stack" and not facecam:
        analysis = analyze_clip_layout(src)
        facecam = analysis.get("base_overlay")
        if not facecam:
            print(
                f"layout warning: no facecam detected anywhere in {Path(src).name}; "
                "downgrading gameplay_stack -> gameplay_crop",
                file=sys.stderr,
            )
            layout = "gameplay_crop"
    if not keep_chat and layout != "gameplay_stack":
        left = _even(int(round(src_w * CHAT_CROP_FRACTION)))
        crop_w = _even(src_w - 2 * left)
        if crop_w >= 2 and left >= 0:
            prefix = f"crop={crop_w}:{src_h}:{left}:0,"
            width = crop_w
            facecam = _remap_facecam(facecam, left, crop_w, src_w)
    face_crop = game_crop = None
    if layout == "gameplay_stack" and facecam:
        frames = _sample_bgrs(src)
        mid_frame = frames[len(frames) // 2] if frames else None
        face_crop, game_crop = _stack_crops(width, height, facecam, mid_frame, frames=frames)
    vf = prefix + _layout_filter(layout, width, height, facecam, face_crop, game_crop)
    return layout, vf


def _segment_at_timestamp(segments: list[dict], timestamp: float) -> dict | None:
    if not segments:
        return None
    t = max(0.0, float(timestamp))
    for seg in segments:
        if float(seg.get("start") or 0.0) <= t <= float(seg.get("end") or 0.0) + 0.05:
            return seg
    return min(
        segments,
        key=lambda seg: min(abs(t - float(seg.get("start") or 0.0)), abs(t - float(seg.get("end") or 0.0))),
    )


def export_clean_frame(
    src: Path,
    dest: Path,
    layout: str,
    timestamp: float,
    facecam: dict | None = None,
    keep_chat: bool = False,
    clip_layout: dict | None = None,
) -> Path:
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    src = Path(src)
    src_w, src_h = _video_size(src)

    # Single-pass parity: reuse precomputed clip_layout segment at `timestamp` when provided
    if clip_layout is not None and (clip_layout.get("segments") or []):
        seg = _segment_at_timestamp(clip_layout["segments"], timestamp)
        if seg is not None:
            mode = _segment_mode(seg)
            if layout == "gameplay_stack" and mode == "split_stack" and (seg.get("overlay") or facecam):
                seg_ov = seg.get("overlay") or facecam
                seg_frames = seg.get("frames") or []
                mid_frame = seg_frames[len(seg_frames) // 2] if seg_frames else None
                face_crop, game_crop = _stack_crops(
                    src_w,
                    src_h,
                    seg_ov,
                    mid_frame,
                    frames=seg_frames,
                    face_center=seg.get("face_center"),
                    face_box=seg.get("face_box"),
                    verified_overlay=True,
                    chat_box=seg.get("chat_box"),
                    bottom_crop=seg.get("bottom_crop"),
                )
                vf = _layout_filter("gameplay_stack", src_w, src_h, seg_ov, face_crop, game_crop)
                filters = [vf, f"drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill"]
                subprocess.check_call(
                    [
                        "ffmpeg", "-y", "-ss", str(max(0.0, float(timestamp))),
                        "-i", str(src.resolve()),
                        "-vf", ",".join(filters),
                        "-frames:v", "1",
                        str(dest.resolve()),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return dest
            if layout == "gameplay_stack" and mode == "fullscreen_face":
                face_ref = seg.get("face_box")
                if face_ref is None and seg.get("face_center") is not None:
                    fc = seg["face_center"]
                    face_ref = {"x": max(0.0, fc[0] - 0.15), "y": max(0.0, fc[1] - 0.20), "w": 0.30, "h": 0.40}
                x, y, w, h = _face_window(src_w, src_h, face_ref)
                vf = f"crop={w}:{h}:{x}:{y},{_cover_crop_filter()},fps=60"
                subprocess.check_call(
                    [
                        "ffmpeg", "-y", "-ss", str(max(0.0, float(timestamp))),
                        "-i", str(src.resolve()),
                        "-vf", vf,
                        "-frames:v", "1",
                        str(dest.resolve()),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return dest
            if layout == "gameplay_stack" and mode == "fullscreen_screen":
                vf = f"{_cover_crop_filter()},fps=60"
                subprocess.check_call(
                    [
                        "ffmpeg", "-y", "-ss", str(max(0.0, float(timestamp))),
                        "-i", str(src.resolve()),
                        "-vf", vf,
                        "-frames:v", "1",
                        str(dest.resolve()),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return dest

    effective_facecam = facecam
    if layout == "gameplay_stack" and not effective_facecam:
        analysis = clip_layout if clip_layout is not None else analyze_clip_layout(src)
        effective_facecam = analysis.get("base_overlay")
    if layout == "gameplay_stack" and effective_facecam:
        probe_jpg = dest.with_name(dest.stem + "_zoom_probe.jpg")
        try:
            subprocess.check_call(
                [
                    "ffmpeg", "-y", "-v", "error", "-ss", str(max(0.0, float(timestamp))),
                    "-i", str(src.resolve()), "-frames:v", "1", str(probe_jpg.resolve()),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            probe_img = cv2.imread(str(probe_jpg))
            zbox = detect_zoom_facecam_box(probe_img, effective_facecam) if probe_img is not None else None
            if zbox:
                effective_facecam = zbox
        except Exception:
            pass
        finally:
            if probe_jpg.exists():
                probe_jpg.unlink()
    layout, vf = _prepare_layout_filter(src, layout, facecam=effective_facecam, keep_chat=keep_chat)
    filters = [vf]
    if layout == "gameplay_stack":
        filters.append(f"drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill")
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-ss", str(max(0.0, float(timestamp))),
            "-i", str(src.resolve()),
            "-vf", ",".join(filters),
            "-frames:v", "1",
            str(dest.resolve()),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return dest


def _hook_card_y(
    layout: str,
    card_h: int,
    title_text: str,
    credit_text: str,
    credit_y: int,
    underline_y: int,
) -> int:
    """Place the TikTok-style hook title in the viewer's natural eye-line (matching viral references)."""
    if title_text:
        min_y = (credit_y + 38) if credit_text else (underline_y + 24)
    else:
        min_y = (credit_y + 42) if credit_text else 80
    if layout == "gameplay_stack":
        # Anchor just above the caption band (STACK_CAPTION_Y=722, top of caption ~656) near the split seam
        target_bottom = STACK_CAPTION_Y - 88
        preferred_y = target_bottom - int(card_h)
        max_y = max(min_y, target_bottom - int(card_h))
        return max(min_y, min(preferred_y, max_y))
    # Full-frame layouts: upper-middle eye-line, well clear of FILL_CAPTION_Y (1280)
    preferred_y = max(min_y, 360)
    max_y = max(min_y, FILL_CAPTION_Y - int(card_h) - 180)
    return max(min_y, min(preferred_y, max_y))


def export_vertical(
    src: Path,
    dest: Path,
    layout: str,
    title: str,
    caption_lines: list[dict],
    facecam: dict | None = None,
    keep_chat: bool = False,
    source_credit: str = "",
    hook_title: str = "",
    hook_duration: float = 5.0,
    hook_style: str = "absurd",
    red_phrases: list[str] | None = None,
    facecam_timeline: list[dict] | None = None,
    clip_layout: dict | None = None,
) -> Path:
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    src = Path(src)
    _validate_caption_timestamps(caption_lines, _video_duration(src))
    src_w, src_h = _video_size(src)
    dynamic_stack_fc: str | None = None
    draws_own_seam = False
    effective_facecam = facecam
    timeline = facecam_timeline
    if clip_layout is not None:
        if effective_facecam is None:
            effective_facecam = clip_layout.get("base_overlay")
        if timeline is None:
            timeline = clip_layout.get("segments") or None
    if layout == "gameplay_stack" and not effective_facecam and not timeline:
        analysis = analyze_clip_layout(src)
        effective_facecam = analysis.get("base_overlay")
        timeline = analysis.get("segments") or None
        if not effective_facecam and not any(_segment_mode(s) == "split_stack" for s in (timeline or [])):
            print(
                f"layout warning: no facecam detected anywhere in {src.name}; "
                "downgrading gameplay_stack -> gameplay_crop",
                file=sys.stderr,
            )
            layout = "gameplay_crop"
    if layout == "gameplay_stack" and (effective_facecam or timeline):
        dynamic_stack_fc, effective_facecam, draws_own_seam = _dynamic_layout_filter(
            src, src_w, src_h, effective_facecam, timeline=timeline
        )
    if dynamic_stack_fc:
        vf = ""
    else:
        layout, vf = _prepare_layout_filter(src, layout, facecam=effective_facecam, keep_chat=keep_chat)
    font = str(TITLE_FONT).replace("\\", "/").replace(":", "\\\\:")
    title_text = str(title or "").strip()
    hook_text = str(hook_title or "").strip()
    hook_dur = max(1.0, min(10.0, float(hook_duration or 5.0)))

    post_filters: list[str] = []
    title_y = 42 if layout == "gameplay_stack" else 80
    underline_y = title_y
    credit_y = title_y

    if title_text:
        title_file = _write_drawtext_file(dest.with_name(dest.stem + "_title.txt"), title_text)
        title_size = TITLE_SIZE
        title_h = TITLE_SIZE
        title_w = 168
        try:
            while title_size >= 52:
                title_font = ImageFont.truetype(str(TITLE_FONT), title_size)
                title_box = title_font.getbbox(title_text)
                title_h = max(1, title_box[3] - title_box[1])
                title_w = max(1, title_box[2] - title_box[0])
                if title_w <= 980:
                    break
                title_size -= 4
        except Exception:
            title_size = TITLE_SIZE
        underline_w = max(120, min(int(title_w * 0.42), 220))
        underline_y = int(title_y + title_h + 16)
        post_filters.extend([
            f"drawtext=fontfile={font}:textfile={_filter_path(title_file)}:x=(w-text_w)/2:y={title_y}:fontsize={title_size}:fontcolor={TITLE_COLOR}:borderw=5:bordercolor=black",
            f"drawbox=x=(iw-{underline_w})/2:y={underline_y}:w={underline_w}:h=6:color={AMBER}:t=fill",
        ])

    credit_text = str(source_credit or "").strip()
    if credit_text:
        credit_file = _write_drawtext_file(dest.with_name(dest.stem + "_credit.txt"), credit_text.upper())
        credit_y = (underline_y + 14) if title_text else (36 if layout == "gameplay_stack" else 64)
        post_filters.append(
            f"drawtext=fontfile={font}:textfile={_filter_path(credit_file)}:x=(w-text_w)/2:y={credit_y}:fontsize=24:fontcolor={TITLE_COLOR}@0.78:borderw=2:bordercolor=black@0.78"
        )

    if layout == "gameplay_stack" and not draws_own_seam:
        post_filters.append(f"drawbox=x=0:y={STACK_TOP - 4}:w=1080:h=8:color=black:t=fill")

    ass_path = dest.with_name(dest.stem + "_captions.ass")
    font_dir = dest.with_name(dest.stem + "_fonts")
    sub_filter = ""
    if caption_lines:
        try:
            annotated_captions = annotate_scream_captions(
                src, caption_lines, red_phrases=red_phrases
            )
        except Exception:
            annotated_captions = caption_lines
        segment_modes = (
            [{"start": s["start"], "end": s["end"], "mode": _segment_mode(s)} for s in timeline]
            if (layout == "gameplay_stack" and timeline)
            else None
        )
        write_ass_captions(ass_path, annotated_captions, layout=layout, segment_modes=segment_modes)
        font_dir.mkdir(parents=True, exist_ok=True)
        if CAPTION_FONT.exists():
            shutil.copy2(CAPTION_FONT, font_dir / CAPTION_FONT.name)
        sub_filter = f"subtitles={ass_path.name}:fontsdir={font_dir.name}"

    hook_png = dest.with_name(dest.stem + "_hook.png")
    try:
        if hook_text:
            _, _, card_h = render_hook_card(hook_text, hook_png, style=hook_style)
            hook_y = _hook_card_y(layout, card_h, title_text, credit_text, credit_y, underline_y)

            if dynamic_stack_fc:
                post_chain = ",".join(post_filters)
                base_chain = (
                    f"{dynamic_stack_fc};[stacked]{post_chain}[base]"
                    if post_chain
                    else f"{dynamic_stack_fc};[stacked]null[base]"
                )
            else:
                base_chain = ",".join([f"[0:v]{vf}", *post_filters]) + "[base]"
            if sub_filter:
                fc = (
                    f"{base_chain};"
                    f"[base][1:v]overlay=x=(W-w)/2:y={hook_y}:enable='between(t,0,{hook_dur:.2f})'[hooked];"
                    f"[hooked]{sub_filter}[outv]"
                )
            else:
                fc = (
                    f"{base_chain};"
                    f"[base][1:v]overlay=x=(W-w)/2:y={hook_y}:enable='between(t,0,{hook_dur:.2f})'[outv]"
                )
            subprocess.check_call(
                [
                    "ffmpeg", "-y",
                    "-i", str(src.resolve()),
                    "-i", str(hook_png.resolve()),
                    "-filter_complex", fc,
                    "-map", "[outv]", "-map", "0:a?",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    str(dest.resolve()),
                ],
                cwd=str(dest.parent.resolve()),
            )
        elif dynamic_stack_fc:
            tail = [*post_filters]
            if sub_filter:
                tail.append(sub_filter)
            tail_chain = ",".join(tail)
            fc = (
                f"{dynamic_stack_fc};[stacked]{tail_chain}[outv]"
                if tail_chain
                else f"{dynamic_stack_fc};[stacked]null[outv]"
            )
            subprocess.check_call(
                [
                    "ffmpeg", "-y",
                    "-i", str(src.resolve()),
                    "-filter_complex", fc,
                    "-map", "[outv]", "-map", "0:a?",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    str(dest.resolve()),
                ],
                cwd=str(dest.parent.resolve()),
            )
        else:
            filters = [vf, *post_filters]
            if sub_filter:
                filters.append(sub_filter)
            subprocess.check_call(
                [
                    "ffmpeg", "-y", "-i", str(src.resolve()),
                    "-vf", ",".join(filters),
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    str(dest.resolve()),
                ],
                cwd=str(dest.parent.resolve()),
            )
    finally:
        for leftover in dest.parent.glob(dest.stem + "_*.txt"):
            leftover.unlink()
        if hook_png.exists():
            hook_png.unlink()
        if ass_path.exists():
            ass_path.unlink()
        if font_dir.exists():
            shutil.rmtree(font_dir)
    return dest


def probe_export(path: Path) -> dict:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,duration",
            "-show_entries", "format=duration",
            "-of", "json", str(path),
        ],
        text=True,
    )
    data = json.loads(raw)
    stream = data["streams"][0]
    num, den = stream["r_frame_rate"].split("/")
    fps = float(num) / float(den or 1)
    duration = float(stream.get("duration") or data.get("format", {}).get("duration") or 0)
    return {
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": fps,
        "duration": duration,
    }
