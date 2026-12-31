import numpy as np

from tools.layout import _detect_faces, expand_overlay_box, is_overlay_face, trim_overlay_box


def test_detect_faces_returns_empty_when_cascade_unavailable(monkeypatch):
    import tools.layout as layout_mod

    monkeypatch.setattr(layout_mod, "_cascade", lambda _name: None)
    gray = np.zeros((100, 100), dtype=np.uint8)
    assert _detect_faces(gray) == []


def test_overlay_face_rejects_tiny_center_detection():
    assert not is_overlay_face({"x": 0.43, "y": 0.13, "w": 0.03, "h": 0.05})
    assert not is_overlay_face({"x": 0.40, "y": 0.30, "w": 0.18, "h": 0.28})


def test_overlay_face_accepts_corner_webcam():
    face = {"x": 0.10, "y": 0.04, "w": 0.12, "h": 0.20}
    assert is_overlay_face(face)
    box = expand_overlay_box(face)
    assert box["x"] == 0.0
    assert box["y"] == 0.0
    assert 0.24 <= box["w"] <= 0.42
    assert 0.22 <= box["h"] <= 0.31


def test_trim_overlay_box_drops_game_sliver():
    image = np.zeros((720, 1280, 3), dtype=np.uint8)
    image[:, :] = (255, 0, 0)
    image[0:240, 0:320] = (0, 255, 0)
    overlay = {"x": 0.0, "y": 0.0, "w": 0.30, "h": 0.34}
    trimmed = trim_overlay_box(image, overlay)
    assert trimmed["w"] < overlay["w"]
    assert trimmed["w"] >= 0.24
    assert trimmed["x"] == 0.0


def test_leaning_back_small_face_and_edge_regions():
    from tools.layout import classify_face_region

    # Leaning-back small face in TL corner (w=0.032, h=0.072) -> corner_cam
    small_tl = {"x": 0.08, "y": 0.05, "w": 0.032, "h": 0.072, "score": 0.65}
    assert classify_face_region(small_tl) == "TL"
    assert is_overlay_face(small_tl)
    # Low-confidence tiny noise rejected
    assert not is_overlay_face({"x": 0.08, "y": 0.05, "w": 0.032, "h": 0.072, "score": 0.40})
    # Edge-anchored webcam regions supported
    assert classify_face_region({"x": 0.04, "y": 0.45, "w": 0.08, "h": 0.12}) == "ML"
    assert classify_face_region({"x": 0.88, "y": 0.45, "w": 0.08, "h": 0.12}) == "MR"
    assert classify_face_region({"x": 0.46, "y": 0.02, "w": 0.08, "h": 0.12}) == "TC"
    assert classify_face_region({"x": 0.46, "y": 0.86, "w": 0.08, "h": 0.12}) == "BC"
    assert classify_face_region({"x": 0.35, "y": 0.22, "w": 0.30, "h": 0.45}) == "fullscreen"


def test_interior_picture_frame_plus_punch_in_zoom_detected_and_excluded():
    from tools.edit import _stack_crops
    from tools.layout import compute_bottom_focus_crop, detect_zoom_facecam_box

    h, w = 720, 1280
    frame = np.full((h, w, 3), 24, dtype=np.uint8)
    # Zoomed 1.65x top-left webcam (0..528, 0..396)
    frame[0:396, 0:528] = (170, 175, 180)
    # High-contrast interior picture frame right at the OLD base right edge x=320!
    frame[40:230, 316:324] = (10, 10, 10)
    frame[40:230, 324:332] = (245, 245, 245)

    base_overlay = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.33}
    base_face = {"x": 0.10, "y": 0.08, "w": 0.08, "h": 0.14}
    # Zoomed face shifted/expanded past old base right edge (x=0.20..0.34)
    zoomed_face = {"x": 0.20, "y": 0.12, "w": 0.14, "h": 0.23, "score": 0.90}

    zbox = detect_zoom_facecam_box(
        frame, base_overlay, yunet_faces=[zoomed_face], base_face=base_face
    )
    assert zbox is not None
    assert zbox["w"] >= 0.38
    assert zbox["h"] >= 0.48

    # Bottom crop must have ZERO overlap with zoomed webcam (< 1% bleed)
    gx, gy, gw, gh = compute_bottom_focus_crop(w, h, zbox, frames=[frame])
    z_right_px = int(round((zbox["x"] + zbox["w"]) * w))
    z_bot_px = int(round((zbox["y"] + zbox["h"]) * h))
    inter_w = max(0, min(gx + gw, z_right_px) - max(gx, 0))
    inter_h = max(0, min(gy + gh, z_bot_px) - max(gy, 0))
    bleed_ratio = (inter_w * inter_h) / float(max(1, gw * gh))
    assert bleed_ratio < 0.01

    # Top crop tracks zoomed face center
    face_crop, _ = _stack_crops(
        w, h, zbox, frame, frames=[frame], face_box=zoomed_face, verified_overlay=True
    )
    fx, fy, fw, fh = face_crop
    face_cx_px = (zoomed_face["x"] + zoomed_face["w"] / 2.0) * w
    assert fx <= face_cx_px <= fx + fw


def test_dominant_quadrant_locking_resists_corner_hijacking(tmp_path, monkeypatch):
    import subprocess
    import tools.layout as layout_mod

    src = tmp_path / "hijack.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x202020:s=640x360:d=5:r=10",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    call_idx = {"n": 0}

    def fake_dets(image):
        i = call_idx["n"]
        call_idx["n"] += 1
        fh, fw = image.shape[:2]
        # Steady streamer face in TL on every frame
        dets = [{
            "x": int(0.06 * fw), "y": int(0.05 * fh),
            "w": int(0.08 * fw), "h": int(0.14 * fh),
            "score": 0.90,
            "cx": int(0.10 * fw), "cy": int(0.12 * fh),
        }]
        # Larger transient in-game face in BR on only 2 frames
        if i in (2, 3):
            dets.append({
                "x": int(0.75 * fw), "y": int(0.68 * fh),
                "w": int(0.15 * fw), "h": int(0.22 * fh),
                "score": 0.85,
                "cx": int(0.82 * fw), "cy": int(0.79 * fh),
            })
        return dets

    monkeypatch.setattr(layout_mod, "_collect_faces_detailed", fake_dets)
    res = layout_mod.analyze_clip_layout(src, sample_fps=2.0)
    assert res["quadrant"] == "TL"
    assert res["base_overlay"] is not None
    assert res["base_overlay"]["x"] <= 0.05
    assert res["base_overlay"]["y"] <= 0.05


def test_bottom_focus_crop_centers_on_bright_modal_and_preserves_geometric_fallback():
    from tools.layout import compute_bottom_focus_crop

    h, w = 720, 1280
    overlay = {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.30}
    # Dark IDE background + bright high-detail modal at x=420..820, y=140..560 + empty dark right sidebar
    frame = np.full((h, w, 3), 15, dtype=np.uint8)
    frame[0:216, 0:320] = (140, 140, 140)
    frame[140:560, 420:820] = (230, 235, 240)
    # Add text-like internal stripes inside modal for strong edge energy
    for row in range(160, 540, 18):
        frame[row : row + 6, 445:795] = (30, 45, 70)

    gx, gy, gw, gh = compute_bottom_focus_crop(w, h, overlay, frames=[frame])
    # Strictly disjoint from padded webcam (320 + 10 = 330)
    assert gx >= 330
    # Centers on the bright modal (~620), NOT drifting into empty dark right sidebar (~960)
    crop_cx = gx + gw / 2.0
    assert abs(crop_cx - 620.0) <= 130.0

    # Backward-compatible geometric midpoint fallback when frames=None
    fgx, fgy, fgw, fgh = compute_bottom_focus_crop(1920, 1080, {"x": 0.0, "y": 0.0, "w": 0.25, "h": 0.33}, frames=None)
    assert fgx >= int(1920 * 0.25)
    remaining_center = (1920 * 0.25 + 1920) / 2.0
    assert abs((fgx + fgw / 2.0) - remaining_center) <= 4


def test_single_frame_flicker_absorbs_cleanly_and_ml_zoom_and_odd_rx_invariants(tmp_path, monkeypatch):
    import subprocess
    import tools.layout as layout_mod
    from tools import edit as edit_mod

    # 1. Single-frame fullscreen flicker must be absorbed by 3-tap filter into ONE clean split_stack segment
    src = tmp_path / "flicker.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x202020:s=640x360:d=4:r=10",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(src),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    idx = {"n": 0}

    def fake_dets(img):
        i = idx["n"]
        idx["n"] += 1
        fh, fw = img.shape[:2]
        if i == 3:
            return [{
                "x": int(0.32 * fw), "y": int(0.20 * fh),
                "w": int(0.36 * fw), "h": int(0.50 * fh),
                "score": 0.90, "cx": int(0.50 * fw), "cy": int(0.48 * fh),
            }]
        return [{
            "x": int(0.06 * fw), "y": int(0.05 * fh),
            "w": int(0.08 * fw), "h": int(0.14 * fh),
            "score": 0.90, "cx": int(0.10 * fw), "cy": int(0.12 * fh),
        }]

    monkeypatch.setattr(layout_mod, "_collect_faces_detailed", fake_dets)
    res = layout_mod.analyze_clip_layout(src, sample_fps=2.0, min_segment_s=0.1)
    assert len(res["segments"]) == 1
    assert res["segments"][0]["mode"] == "split_stack"
    assert res["segments"][0]["face_center"][0] < 0.25

    # 2. ML (middle-left) webcam zoom stays vertically centered (does NOT snap to y2=1.0 bottom edge)
    frame = np.full((720, 1280, 3), 25, dtype=np.uint8)
    base_ml = {"x": 0.0, "y": 0.35, "w": 0.22, "h": 0.30}
    base_f = {"x": 0.06, "y": 0.43, "w": 0.08, "h": 0.14}
    zoom_f = {"x": 0.12, "y": 0.40, "w": 0.14, "h": 0.22, "score": 0.9}
    zbox = layout_mod.detect_zoom_facecam_box(frame, base_ml, yunet_faces=[zoom_f], base_face=base_f)
    assert zbox is not None
    assert zbox["y"] > 0.10
    assert (zbox["y"] + zbox["h"]) < 0.92

    # 3. _fit_aspect_inside with odd rx returns even x >= rx so edit._clamp_box never intrudes
    crop = layout_mod._fit_aspect_inside(331, 0, 1280 - 331, 720, 1080.0 / 1152.0, 331.0, 360.0)
    assert crop[0] % 2 == 0 and crop[0] >= 331
    clamped = edit_mod._clamp_box(*crop, 1280, 720)
    assert clamped[0] >= 331
