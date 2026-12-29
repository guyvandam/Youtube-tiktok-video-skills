"""Playwright + FFmpeg render pipeline for Interview Videos v4.

Builds a timed manifest and mastered audio, screenshots the HTML stage, and
encodes a 1080x1920 H.264 MP4. Parallel workers each write a video segment;
ffmpeg concatenates those segments and muxes the mastered audio.
"""

from __future__ import annotations

import asyncio
import io
import json
import queue
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from interview_videos.v4.audio_mix import mix_episode_audio
from interview_videos.v4.episodes import get_episode
from interview_videos.v4.schema import (
    TimelineCue,
    TimelineManifest,
    manifest_to_dict,
    write_manifest,
)
from interview_videos.v4.verify import verify_episode
from interview_videos.v4.voice import DEFAULT_VOICE, synthesize_cues

V2_ROOT = Path(__file__).resolve().parent
OUTPUT = V2_ROOT / "output"

_STAGE_SIZE = (1080, 1920)
_QA_CELLS = 9
_LABEL_FONT = V2_ROOT / "assets" / "fonts" / "sans-bold.ttf"


class _QuietHandler(SimpleHTTPRequestHandler):
    """Serve the v2 tree with JavaScript MIME types and no access logs."""

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".html": "text/html; charset=utf-8",
        ".json": "application/json",
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".ttf": "font/ttf",
        ".wav": "audio/wav",
        ".mp4": "video/mp4",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".md": "text/markdown; charset=utf-8",
    }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(V2_ROOT), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def handle(self) -> None:
        try:
            super().handle()
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            return


class _V2Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128

    def serve_forever(self, poll_interval: float = 0.1) -> None:  # type: ignore[override]
        ready = getattr(self, "_serving_ready", None)
        if ready is not None:
            ready.set()
        super().serve_forever(poll_interval=poll_interval)


def _serve_v2_root() -> tuple[ThreadingHTTPServer, int]:
    """Start a quiet threaded server for the v2 directory on 127.0.0.1:0."""
    httpd = _V2Server(("127.0.0.1", 0), _QuietHandler)
    ready = threading.Event()
    httpd._serving_ready = ready  # type: ignore[attr-defined]
    thread = threading.Thread(target=httpd.serve_forever, name="v2-stage-http", daemon=True)
    httpd._v2_thread = thread  # type: ignore[attr-defined]
    thread.start()
    if not ready.wait(5):
        httpd.server_close()
        raise RuntimeError("Local stage server did not start")
    port = int(httpd.server_address[1])
    return httpd, port


def _stop_server(httpd: ThreadingHTTPServer) -> None:
    thread = getattr(httpd, "_v2_thread", None)
    try:
        httpd.shutdown()
    finally:
        httpd.server_close()
    if thread is not None:
        thread.join(timeout=2)


def _subprocess_kwargs() -> dict[str, Any]:
    if sys.platform == "win32":
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}


def _fmt_clock(seconds: float) -> str:
    if seconds < 0:
        seconds = 0.0
    minutes = int(seconds // 60)
    remain = seconds - (minutes * 60)
    return f"{minutes:02d}:{remain:05.2f}"


def _write_storyboard(
    manifest: TimelineManifest,
    path: Path,
    audio_metrics: dict[str, float],
    verified_answer: str,
) -> None:
    lines = [
        f"# {manifest.title}",
        "",
        (
            f"{manifest.badge} · {manifest.track} · `{manifest.slug}`"
            if manifest.badge
            else f"{manifest.track} · `{manifest.slug}`"
        ),
        "",
        (
            f"{manifest.duration:.2f}s · {manifest.fps} fps · "
            f"{manifest.width}×{manifest.height}"
        ),
        f"Verified answer: {verified_answer}",
        (
            "Audio: "
            f"{audio_metrics['integrated_lufs']:.1f} LUFS · "
            f"peak {audio_metrics['max_peak_db']:.1f} dBFS · "
            f"{audio_metrics['duration_s']:.2f}s"
        ),
        "",
        "## Cues",
        "",
    ]
    for cue in manifest.cues:
        lines.append(
            f"### {_fmt_clock(cue.start)} · {cue.id} · {cue.scene} · {cue.style}"
        )
        lines.append("")
        lines.append(
            f"Speech {_fmt_clock(cue.start)}–{_fmt_clock(cue.speech_end)}"
            f" · hold {_fmt_clock(cue.speech_end)}–{_fmt_clock(cue.end)}"
            f" ({cue.pause_duration:.2f}s)"
        )
        expression = cue.stage_state.get("expression") if cue.stage_state else None
        if expression:
            lines.append(f"Stage expression: {expression}")
        lines.append("")
        lines.append(f"> {cue.text.strip()}")
        if cue.subtitle:
            lines.append("")
            lines.append(f"Subtitle: {cue.subtitle}")
        lines.append("")
    lines.append("## Sound effects")
    lines.append("")
    if manifest.sfx_events:
        for event in manifest.sfx_events:
            kind = event.get("kind", "sfx")
            when = float(event.get("time", 0.0))
            gain = float(event.get("gain_db", 0.0))
            lines.append(f"- {_fmt_clock(when)} · {kind} · {gain:.1f} dB")
    else:
        lines.append("None.")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def build_episode_assets(
    slug: str,
    out_dir: Path | None = None,
    fps: int = 60,
    voice: str = DEFAULT_VOICE,
    provider: str = "kokoro",
) -> tuple[TimelineManifest, Path, Path]:
    """Verify, synthesize, mix, and write the manifest plus a readable storyboard.

    Returns the manifest, the mastered ``audio.wav`` path, and the manifest path.
    """
    fps = int(fps)
    if fps <= 0:
        raise ValueError(f"fps must be positive, got {fps}")

    report = verify_episode(slug)
    if not report.get("ok"):
        raise RuntimeError(f"Episode {slug} failed verification: {report}")

    episode = get_episode(slug)
    target = OUTPUT / slug if out_dir is None else Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)

    voice_wav = target / "voice.wav"
    timeline_cues, lip_sync, sfx_events, pause_windows, total_duration = synthesize_cues(
        episode.cues,
        cache_dir=V2_ROOT / ".cache",
        out_voice_wav=voice_wav,
        voice=voice,
        provider=provider,
        fps=fps,
    )
    if total_duration <= 0:
        raise RuntimeError(f"Episode {slug} produced zero-length narration")

    audio_wav = target / "audio.wav"
    audio_metrics = mix_episode_audio(
        voice_wav,
        float(total_duration),
        sfx_events,
        pause_windows,
        episode.track,
        audio_wav,
    )
    manifest = TimelineManifest(
        slug=episode.slug,
        track=episode.track,
        title=episode.title,
        fps=fps,
        width=_STAGE_SIZE[0],
        height=_STAGE_SIZE[1],
        duration=float(total_duration),
        has_host=episode.has_host,
        host_persona=episode.host_persona,
        cues=timeline_cues,
        lip_sync=lip_sync,
        sfx_events=sfx_events,
        payload=dict(episode.payload),
        badge=episode.badge,
        cover=dict(episode.cover),
    )
    manifest_path = target / "manifest.json"
    write_manifest(manifest, manifest_path)
    _write_storyboard(
        manifest,
        target / "storyboard.md",
        audio_metrics,
        verified_answer=str(report.get("answer", "")),
    )
    return manifest, audio_wav, manifest_path


def _clamp_time(time_sec: float, duration: float) -> float:
    if duration <= 0:
        return 0.0
    if time_sec < 0:
        return 0.0
    if time_sec > duration:
        return duration
    return float(time_sec)


def _find_cue(
    cues: list[TimelineCue],
    *ids: str,
    scene: str | None = None,
    min_pause: float | None = None,
) -> TimelineCue | None:
    by_id = {cue.id: cue for cue in cues}
    for cue_id in ids:
        if cue_id in by_id:
            return by_id[cue_id]
    if scene is not None:
        for cue in cues:
            if cue.scene == scene:
                return cue
    if min_pause is not None:
        for cue in cues:
            if cue.pause_duration >= min_pause:
                return cue
    return None


def _cue_index(cues: list[TimelineCue], cue: TimelineCue | None) -> int | None:
    if cue is None:
        return None
    for index, candidate in enumerate(cues):
        if candidate is cue or candidate.id == cue.id:
            return index
    return None


def _speech_sample(cue: TimelineCue, fraction: float, duration: float) -> float:
    start = float(cue.start)
    speech_end = float(cue.speech_end)
    span = speech_end - start
    if span <= 0.05:
        return _clamp_time(start, duration)
    margin = min(0.08, span * 0.12)
    usable = max(0.0, span - (2 * margin))
    return _clamp_time(start + margin + (usable * fraction), duration)


def _pause_sample(cue: TimelineCue, duration: float) -> float:
    if float(cue.end) > float(cue.speech_end) + 0.05:
        midpoint = (float(cue.speech_end) + float(cue.end)) / 2.0
        return _clamp_time(midpoint, duration)
    return _speech_sample(cue, 0.5, duration)


def _has_label(samples: list[tuple[float, str]], label: str) -> bool:
    return any(existing == label or existing.startswith(f"{label} ") for _, existing in samples)


def _select_cue_samples(manifest: TimelineManifest) -> list[tuple[float, str]]:
    cues = list(manifest.cues)
    duration = float(manifest.duration)
    if not cues:
        if duration <= 0:
            return [(0.0, "beat")]
        return [
            (_clamp_time(duration * index / 8.0, duration), "beat")
            for index in range(_QA_CELLS)
        ]

    question = _find_cue(cues, "question", scene="question", min_pause=1.5)
    answer = _find_cue(cues, "answer", scene="answer")
    outro = _find_cue(cues, "outro", scene="outro")
    if outro is None:
        outro = cues[-1]

    samples: list[tuple[float, str]] = [
        (_speech_sample(cues[0], 0.35, duration), cues[0].id)
    ]
    question_index = _cue_index(cues, question)
    if question_index is None:
        question_index = 0
    for cue in cues[1:question_index]:
        samples.append((_speech_sample(cue, 0.45, duration), cue.id))
    if question is not None:
        samples.append((_pause_sample(question, duration), f"{question.id} pause"))

    answer_index = _cue_index(cues, answer)
    later_end = answer_index if answer_index is not None else len(cues)
    later_start = question_index + 1 if question is not None else 1
    for cue in cues[later_start:later_end]:
        if outro is not None and cue.id == outro.id and cue is not answer:
            continue
        samples.append((_speech_sample(cue, 0.5, duration), cue.id))

    if answer is not None and not _has_label(samples, answer.id):
        samples.append((_speech_sample(answer, 0.55, duration), answer.id))
    if (
        outro is not None
        and outro is not cues[0]
        and outro is not answer
        and not _has_label(samples, outro.id)
    ):
        samples.append((_speech_sample(outro, 0.45, duration), outro.id))
    return samples


def _is_protected_sample(samples: list[tuple[float, str]], index: int) -> bool:
    label = samples[index][1]
    if index == 0:
        return True
    if label.endswith(" pause"):
        return True
    return label in {"answer", "outro"}


def _trim_samples(
    samples: list[tuple[float, str]],
    count: int,
) -> list[tuple[float, str]]:
    ordered = sorted(samples, key=lambda item: item[0])
    while len(ordered) > count:
        drop_at: int | None = None
        closest_gap: float | None = None
        for index in range(len(ordered)):
            if _is_protected_sample(ordered, index):
                continue
            previous = ordered[index - 1][0] if index else ordered[index][0]
            nxt = ordered[index + 1][0] if index + 1 < len(ordered) else ordered[index][0]
            gap = (ordered[index][0] - previous) + (nxt - ordered[index][0])
            if drop_at is None or closest_gap is None or gap < closest_gap:
                drop_at = index
                closest_gap = gap
        if drop_at is None:
            drop_at = len(ordered) // 2
        del ordered[drop_at]
    return ordered


def _pad_samples(
    samples: list[tuple[float, str]],
    count: int,
    duration: float,
) -> list[tuple[float, str]]:
    ordered = list(samples)
    guard = 0
    while len(ordered) < count and guard < count + 4:
        guard += 1
        if duration <= 0:
            ordered.append((0.0, "beat"))
            continue
        points = [0.0, *[time_sec for time_sec, _label in ordered], duration]
        best_gap = -1.0
        midpoint = 0.0
        for left, right in zip(points, points[1:]):
            gap = right - left
            if gap > best_gap:
                best_gap = gap
                midpoint = (left + right) / 2.0
        midpoint = _clamp_time(midpoint, duration)
        insert_at = 0
        for time_sec, _label in ordered:
            if time_sec < midpoint:
                insert_at += 1
            else:
                break
        ordered.insert(insert_at, (midpoint, "beat"))
    return ordered


def _separate_samples(
    samples: list[tuple[float, str]],
    duration: float,
) -> list[tuple[float, str]]:
    if len(samples) <= 1:
        return samples
    times = [time_sec for time_sec, _label in samples]
    if all(times[index] + 1e-3 < times[index + 1] for index in range(len(times) - 1)):
        return samples
    min_gap = 1.0 / 60.0 if duration > 0 else 0.0
    separated: list[tuple[float, str]] = []
    last = -min_gap
    for time_sec, label in samples:
        if time_sec <= last:
            time_sec = last + min_gap
        time_sec = min(time_sec, duration if duration > 0 else time_sec)
        separated.append((time_sec, label))
        last = time_sec
    return separated


def _qa_timestamps(manifest: TimelineManifest) -> list[tuple[float, str]]:
    """Nine story beats: opener, question pause, later cues, answer, and outro."""
    duration = max(0.0, float(manifest.duration))
    samples = _trim_samples(_select_cue_samples(manifest), _QA_CELLS)
    samples = _pad_samples(samples, _QA_CELLS, duration)
    samples = _separate_samples(samples, duration)
    while len(samples) < _QA_CELLS:
        samples.append((_clamp_time(duration, duration), "beat"))
    trimmed = samples[:_QA_CELLS]
    return [
        (round(_clamp_time(time_sec, duration), 4), label)
        for time_sec, label in trimmed
    ]


def _label_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    if _LABEL_FONT.is_file():
        return ImageFont.truetype(str(_LABEL_FONT), size=size)
    return ImageFont.load_default()


def _ellipsize(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> str:
    if draw.textlength(text, font=font) <= max_width:
        return text
    trimmed = text
    while trimmed and draw.textlength(f"{trimmed}…", font=font) > max_width:
        trimmed = trimmed[:-1]
    return f"{trimmed}…" if trimmed else "…"


def _composite_contact_sheet(
    frames: list[tuple[Path, float, str]],
    dest: Path,
) -> None:
    cell_w, cell_h = 360, 640
    sheet = Image.new("RGB", (cell_w * 3, cell_h * 3), (8, 10, 14))
    font = _label_font(20)
    for index, (path, time_sec, label) in enumerate(frames):
        with Image.open(path) as shot:
            cell = shot.convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(cell)
        bar_top = cell_h - 44
        draw.rectangle((0, bar_top, cell_w, cell_h), fill=(0, 0, 0))
        text = _ellipsize(draw, f"{time_sec:05.2f}s  {label}", font, cell_w - 20)
        draw.text((10, bar_top + 10), text, font=font, fill=(247, 243, 233))
        column = index % 3
        row = index // 3
        sheet.paste(cell, (column * cell_w, row * cell_h))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, format="JPEG", quality=90)


def _evaluate(page: Any, expression: str, *args: Any) -> Any:
    """Evaluate a JS function. Playwright accepts one argument, so extra args are packed."""
    if len(args) == 1:
        return page.evaluate(expression, args[0])
    if not args:
        return page.evaluate(expression)
    packed = f"(args) => (({expression})(...args))"
    return page.evaluate(packed, list(args))


def _raise_page_errors(errors: list[str]) -> None:
    if errors:
        raise RuntimeError(f"Stage page error: {errors[0]}")


def _launch_kwargs() -> dict[str, Any]:
    return {"headless": True, "args": ["--hide-scrollbars"]}


def _page_kwargs() -> dict[str, Any]:
    return {"viewport": {"width": 1080, "height": 1920}, "device_scale_factor": 1}


def _assert_stage_box(page: Any) -> None:
    box = page.locator("#stage").bounding_box()
    if box is None:
        raise RuntimeError("Stage element #stage was not found")
    width = float(box["width"])
    height = float(box["height"])
    if abs(width - 1080) > 2 or abs(height - 1920) > 2:
        raise RuntimeError(f"#stage bounding box is {width:.1f}x{height:.1f}, expected 1080x1920")


def _ensure_exact_cover(path: Path) -> None:
    with Image.open(path) as image:
        if image.size == _STAGE_SIZE and image.mode == "RGB":
            return
        rgb = image.convert("RGB")
        if rgb.size != _STAGE_SIZE:
            rgb = rgb.resize(_STAGE_SIZE, Image.Resampling.LANCZOS)
        rgb.load()
    rgb.save(path, format="JPEG", quality=90)


def audit_frame_geometry(
    manifest: TimelineManifest | dict[str, Any],
    manifest_path: Path | None = None,
    sample_times: list[float] | None = None,
    *,
    post_render_js: str | None = None,
) -> dict[str, Any]:
    """Audit visible ``[data-box]`` elements for safe-zone bounds and overlaps.

    Checks every visible ``[data-box]`` (effective opacity > 0.05, width > 2,
    height > 2) at each sample timestamp against:
      1. Safe bounds: ``x >= 44``, ``x + w <= 1036``, ``y >= 170``, ``y + h <= 1520``.
      2. Pairwise overlap: no two boxes (unless either has
         ``data-allow-overlap="true"`` or one contains the other) overlap by
         more than ``4px`` in both X and Y.
    """
    if manifest_path is not None:
        mp = Path(manifest_path)
        if not mp.is_file():
            raise FileNotFoundError(mp)

    if isinstance(manifest, TimelineManifest):
        payload = manifest_to_dict(manifest)
        default_times = [t for t, _label in _qa_timestamps(manifest)]
    else:
        payload = dict(manifest)
        duration = float(payload.get("duration") or 0.0)
        default_times = [0.0] if duration <= 0 else [round(duration * i / 8.0, 4) for i in range(_QA_CELLS)]

    times = default_times if sample_times is None else [float(t) for t in sample_times]

    safe_x_min = 44.0
    safe_x_max = 1036.0
    safe_y_min = 170.0
    safe_y_max = 1520.0
    overlap_tol = 4.0
    svg_text_overlap_tol = 3.0
    svg_text_clip_tol = 4.0

    collect_boxes_js = """
    () => {
      const stage = document.getElementById("stage");
      if (!stage) return { boxes: [], svgTexts: [] };
      const stageRect = stage.getBoundingClientRect();
      const els = Array.from(stage.querySelectorAll("[data-box]"));
      const visible = [];
      for (const el of els) {
        const rect = el.getBoundingClientRect();
        if (rect.width <= 2 || rect.height <= 2) continue;
        let opacity = 1.0;
        let hidden = false;
        let cur = el;
        while (cur && cur !== stage.parentElement) {
          const cs = window.getComputedStyle(cur);
          if (cs.display === "none" || cs.visibility === "hidden") {
            hidden = true;
            break;
          }
          const op = parseFloat(cs.opacity);
          if (Number.isFinite(op)) opacity *= op;
          cur = cur.parentElement;
        }
        if (hidden || opacity <= 0.05) continue;
        visible.push({ el, rect, opacity });
      }
      const boxes = visible.map((item, idx) => {
        const descendants = [];
        for (let j = 0; j < visible.length; j += 1) {
          if (j !== idx && item.el.contains(visible[j].el)) {
            descendants.push(j);
          }
        }
        return {
          index: idx,
          name: item.el.getAttribute("data-box") || item.el.id || `box_${idx}`,
          x: item.rect.left - stageRect.left,
          y: item.rect.top - stageRect.top,
          w: item.rect.width,
          h: item.rect.height,
          opacity: item.opacity,
          allowOverlap: item.el.getAttribute("data-allow-overlap") === "true",
          descendants,
        };
      });

      const svgTexts = [];
      for (let idx = 0; idx < visible.length; idx += 1) {
        const item = visible[idx];
        const boxName = boxes[idx].name;
        const boxX = boxes[idx].x;
        const boxY = boxes[idx].y;
        const boxW = boxes[idx].w;
        const boxH = boxes[idx].h;
        if (item.el.closest("#host-layer") || item.el.closest("#host-root")) continue;
        const textNodes = Array.from(item.el.querySelectorAll("svg text"));
        for (const tn of textNodes) {
          if (tn.closest("#host-layer") || tn.closest("#host-root")) continue;
          const rawText = (tn.textContent || "").trim();
          if (!rawText) continue;
          const rect = tn.getBoundingClientRect();
          if (rect.width <= 1 || rect.height <= 1) continue;
          let opacity = 1.0;
          let hidden = false;
          let allowOv = false;
          let cur = tn;
          while (cur && cur !== stage.parentElement) {
            if (cur.getAttribute && cur.getAttribute("data-allow-overlap") === "true") {
              allowOv = true;
            }
            const cs = window.getComputedStyle(cur);
            if (cs.display === "none" || cs.visibility === "hidden") {
              hidden = true;
              break;
            }
            const op = parseFloat(cs.opacity);
            if (Number.isFinite(op)) opacity *= op;
            cur = cur.parentElement;
          }
          if (hidden || opacity <= 0.05) continue;
          svgTexts.push({
            boxIndex: idx,
            boxName,
            boxRect: [boxX, boxY, boxW, boxH],
            text: rawText,
            x: rect.left - stageRect.left,
            y: rect.top - stageRect.top,
            w: rect.width,
            h: rect.height,
            allowOverlap: allowOv,
          });
        }
      }
      return { boxes, svgTexts };
    }
    """

    violations: list[dict[str, Any]] = []
    httpd, port = _serve_v2_root()
    browser = None
    playwright = None
    try:
        from playwright.sync_api import sync_playwright

        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(**_launch_kwargs())
        page = browser.new_page(**_page_kwargs())
        page.set_default_timeout(60_000)
        errors: list[str] = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        stage_url = f"http://127.0.0.1:{port}/stage/index.html"
        try:
            page.goto(stage_url, wait_until="load", timeout=60_000)
            page.wait_for_function("() => typeof window.loadEpisode === 'function'")
        except Exception:
            _raise_page_errors(errors)
            raise
        _raise_page_errors(errors)
        ready = _evaluate(page, "(m) => window.loadEpisode(m)", payload)
        _raise_page_errors(errors)
        if not isinstance(ready, dict) or not ready.get("ready"):
            raise RuntimeError(f"loadEpisode did not become ready: {ready!r}")
        _assert_stage_box(page)

        for time_sec in times:
            _evaluate(page, "(t, mode) => window.renderAt(t, mode)", time_sec, "video")
            if post_render_js is not None:
                page.evaluate(post_render_js)
            _raise_page_errors(errors)
            collected = page.evaluate(collect_boxes_js)
            _raise_page_errors(errors)
            boxes = collected.get("boxes", []) if isinstance(collected, dict) else collected
            svg_texts = collected.get("svgTexts", []) if isinstance(collected, dict) else []

            for box in boxes:
                x = float(box["x"])
                y = float(box["y"])
                w = float(box["w"])
                h = float(box["h"])
                x2 = x + w
                y2 = y + h
                oob_reasons: list[str] = []
                if x < safe_x_min:
                    oob_reasons.append(f"x={x:.1f} < {safe_x_min:.0f}")
                if x2 > safe_x_max:
                    oob_reasons.append(f"x+w={x2:.1f} > {safe_x_max:.0f}")
                if y < safe_y_min:
                    oob_reasons.append(f"y={y:.1f} < {safe_y_min:.0f}")
                if y2 > safe_y_max:
                    oob_reasons.append(f"y+h={y2:.1f} > {safe_y_max:.0f}")
                if oob_reasons:
                    violations.append(
                        {
                            "type": "safe_zone",
                            "time": time_sec,
                            "box": box["name"],
                            "rect": [round(x, 1), round(y, 1), round(w, 1), round(h, 1)],
                            "detail": "; ".join(oob_reasons),
                        }
                    )

            for i in range(len(boxes)):
                a = boxes[i]
                if a["allowOverlap"]:
                    continue
                a_desc = set(a["descendants"])
                ax1, ay1 = float(a["x"]), float(a["y"])
                ax2, ay2 = ax1 + float(a["w"]), ay1 + float(a["h"])
                for j in range(i + 1, len(boxes)):
                    b = boxes[j]
                    if b["allowOverlap"]:
                        continue
                    if j in a_desc or i in set(b["descendants"]):
                        continue
                    bx1, by1 = float(b["x"]), float(b["y"])
                    bx2, by2 = bx1 + float(b["w"]), by1 + float(b["h"])
                    ov_x = min(ax2, bx2) - max(ax1, bx1)
                    ov_y = min(ay2, by2) - max(ay1, by1)
                    if ov_x > overlap_tol and ov_y > overlap_tol:
                        violations.append(
                            {
                                "type": "overlap",
                                "time": time_sec,
                                "boxes": [a["name"], b["name"]],
                                "overlap_px": [round(ov_x, 1), round(ov_y, 1)],
                                "rects": [
                                    [round(ax1, 1), round(ay1, 1), round(float(a["w"]), 1), round(float(a["h"]), 1)],
                                    [round(bx1, 1), round(by1, 1), round(float(b["w"]), 1), round(float(b["h"]), 1)],
                                ],
                            }
                        )

            # Audit SVG <text> clipping against owning [data-box] and pairwise overlaps within each [data-box]
            texts_by_box: dict[int, list[dict[str, Any]]] = {}
            for item in svg_texts:
                bidx = int(item["boxIndex"])
                texts_by_box.setdefault(bidx, []).append(item)
                bx, by, bw, bh = [float(v) for v in item["boxRect"]]
                tx1 = float(item["x"])
                ty1 = float(item["y"])
                tx2 = tx1 + float(item["w"])
                ty2 = ty1 + float(item["h"])
                clip_reasons: list[str] = []
                if tx1 < bx - svg_text_clip_tol:
                    clip_reasons.append(f"x={tx1:.1f} < box_x={bx:.1f}")
                if tx2 > bx + bw + svg_text_clip_tol:
                    clip_reasons.append(f"x2={tx2:.1f} > box_x2={bx + bw:.1f}")
                if ty1 < by - svg_text_clip_tol:
                    clip_reasons.append(f"y={ty1:.1f} < box_y={by:.1f}")
                if ty2 > by + bh + svg_text_clip_tol:
                    clip_reasons.append(f"y2={ty2:.1f} > box_y2={by + bh:.1f}")
                if clip_reasons and not item.get("allowOverlap"):
                    violations.append(
                        {
                            "type": "svg_text_clip",
                            "time": time_sec,
                            "box": item["boxName"],
                            "text": item["text"],
                            "rect": [round(tx1, 1), round(ty1, 1), round(float(item["w"]), 1), round(float(item["h"]), 1)],
                            "box_rect": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                            "detail": "; ".join(clip_reasons),
                        }
                    )

            for _bidx, items in texts_by_box.items():
                for i in range(len(items)):
                    a = items[i]
                    if a.get("allowOverlap"):
                        continue
                    ax1, ay1 = float(a["x"]), float(a["y"])
                    ax2, ay2 = ax1 + float(a["w"]), ay1 + float(a["h"])
                    for j in range(i + 1, len(items)):
                        b = items[j]
                        if b.get("allowOverlap"):
                            continue
                        bx1, by1 = float(b["x"]), float(b["y"])
                        bx2, by2 = bx1 + float(b["w"]), by1 + float(b["h"])
                        ov_x = min(ax2, bx2) - max(ax1, bx1)
                        ov_y = min(ay2, by2) - max(ay1, by1)
                        if ov_x > svg_text_overlap_tol and ov_y > svg_text_overlap_tol:
                            violations.append(
                                {
                                    "type": "svg_text_overlap",
                                    "time": time_sec,
                                    "box": a["boxName"],
                                    "texts": [a["text"], b["text"]],
                                    "overlap_px": [round(ov_x, 1), round(ov_y, 1)],
                                    "rects": [
                                        [round(ax1, 1), round(ay1, 1), round(float(a["w"]), 1), round(float(a["h"]), 1)],
                                        [round(bx1, 1), round(by1, 1), round(float(b["w"]), 1), round(float(b["h"]), 1)],
                                    ],
                                }
                            )

        return {
            "ok": len(violations) == 0,
            "violations": violations,
            "checked_frames": len(times),
        }
    finally:
        if browser is not None:
            browser.close()
        if playwright is not None:
            playwright.stop()
        _stop_server(httpd)


def render_qa_sheet(
    manifest: TimelineManifest,
    manifest_path: Path,
    out_dir: Path,
    safe_zones: bool = False,
) -> tuple[Path, Path]:
    """Screenshot a cover and a 3x3 timestamped contact sheet of the stage."""
    manifest_path = Path(manifest_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)

    payload = manifest_to_dict(manifest)
    httpd, port = _serve_v2_root()
    browser = None
    playwright = None
    try:
        from playwright.sync_api import sync_playwright

        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(**_launch_kwargs())
        page = browser.new_page(**_page_kwargs())
        page.set_default_timeout(60_000)
        errors: list[str] = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        query = "?safezones=1" if safe_zones else ""
        stage_url = f"http://127.0.0.1:{port}/stage/index.html{query}"
        try:
            page.goto(stage_url, wait_until="load", timeout=60_000)
            page.wait_for_function("() => typeof window.loadEpisode === 'function'")
        except Exception:
            _raise_page_errors(errors)
            raise
        _raise_page_errors(errors)
        ready = _evaluate(page, "(m) => window.loadEpisode(m)", payload)
        _raise_page_errors(errors)
        if not isinstance(ready, dict) or not ready.get("ready"):
            raise RuntimeError(f"loadEpisode did not become ready: {ready!r}")
        _evaluate(page, "(t, mode) => window.renderAt(t, mode)", 0, "cover")
        _raise_page_errors(errors)
        _assert_stage_box(page)

        cover_path = out_dir / "cover.jpg"
        page.locator("#stage").screenshot(
            path=str(cover_path),
            type="jpeg",
            quality=90,
            animations="disabled",
            scale="css",
        )
        _ensure_exact_cover(cover_path)

        qa_path = out_dir / "qa_sheet.jpg"
        samples = _qa_timestamps(manifest)
        with tempfile.TemporaryDirectory(prefix="v2qa_") as tmp:
            tmp_dir = Path(tmp)
            frames: list[tuple[Path, float, str]] = []
            for index, (time_sec, label) in enumerate(samples):
                _evaluate(page, "(t, mode) => window.renderAt(t, mode)", time_sec, "video")
                _raise_page_errors(errors)
                shot = tmp_dir / f"qa_{index:02d}.jpg"
                page.locator("#stage").screenshot(
                    path=str(shot),
                    type="jpeg",
                    quality=85,
                    animations="disabled",
                    scale="css",
                )
                frames.append((shot, time_sec, label))
            _composite_contact_sheet(frames, qa_path)
        return qa_path, cover_path
    finally:
        if browser is not None:
            browser.close()
        if playwright is not None:
            playwright.stop()
        _stop_server(httpd)


def probe_video(mp4_path: Path) -> dict[str, Any]:
    """Return width, height, fps, codecs, pixel format, and duration for an MP4."""
    path = Path(mp4_path)
    if not path.is_file():
        raise FileNotFoundError(path)

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_streams",
        "-show_format",
        str(path),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        check=False,
        **_subprocess_kwargs(),
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace")[-800:]
        raise RuntimeError(f"ffprobe failed ({proc.returncode}): {detail}")
    data = json.loads(proc.stdout.decode("utf-8"))
    streams = data.get("streams") or []
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    if video is None:
        raise RuntimeError(f"No video stream in {path}")
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    rate = str(video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1")
    fps = _parse_frame_rate(rate)
    format_info = data.get("format") or {}
    raw_duration = format_info.get("duration", video.get("duration", 0))
    try:
        duration = float(raw_duration)
    except (TypeError, ValueError):
        duration = 0.0
    return {
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "fps": fps,
        "vcodec": video.get("codec_name"),
        "acodec": None if audio is None else audio.get("codec_name"),
        "pix_fmt": video.get("pix_fmt"),
        "duration": duration,
    }


def _parse_frame_rate(rate: str) -> float:
    if not rate or rate in {"0/0", "N/A"}:
        return 0.0
    if "/" in rate:
        numerator, denominator = rate.split("/", 1)
        den = float(denominator)
        if den == 0:
            return 0.0
        return float(numerator) / den
    return float(rate)


def _ffmpeg_segment_command(seg_path: Path, fps: int) -> list[str]:
    return [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "image2pipe",
        "-vcodec",
        "mjpeg",
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=1080:1920:in_range=jpeg:out_range=tv,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-bf",
        "0",
        "-r",
        str(fps),
        str(seg_path),
    ]


def _run_ffmpeg(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, check=False, **_subprocess_kwargs())
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace")[-2000:]
        raise RuntimeError(f"ffmpeg failed ({proc.returncode}): {detail}")


class _SegmentEncoder:
    """Background ffmpeg process that consumes JPEG frames into one segment MP4."""

    def __init__(self, cmd: list[str]) -> None:
        self.cmd = cmd
        self.queue: queue.Queue[bytes | None] = queue.Queue(maxsize=3)
        self.done = threading.Event()
        self.error: BaseException | None = None
        self._proc: subprocess.Popen[bytes] | None = None
        self._thread = threading.Thread(target=self._run, name="v2-ffmpeg", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        proc: subprocess.Popen[bytes] | None = None
        stderr_parts: list[bytes] = []
        try:
            proc = subprocess.Popen(
                self.cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                bufsize=0,
                **_subprocess_kwargs(),
            )
            self._proc = proc
            assert proc.stdin is not None and proc.stderr is not None

            def _read_stderr() -> None:
                assert proc is not None and proc.stderr is not None
                stderr_parts.append(proc.stderr.read())

            reader = threading.Thread(target=_read_stderr, name="v2-ffmpeg-err", daemon=True)
            reader.start()
            while True:
                frame = self.queue.get()
                if frame is None:
                    break
                proc.stdin.write(frame)
                proc.stdin.flush()
            proc.stdin.close()
            code = proc.wait()
            reader.join()
            if code != 0:
                detail = b"".join(stderr_parts).decode("utf-8", "replace")[-2000:]
                raise RuntimeError(f"ffmpeg segment failed ({code}): {detail}")
        except Exception as exc:
            self.error = exc
            if proc is not None and proc.poll() is None:
                proc.kill()
                proc.wait()
        finally:
            self.done.set()

    async def push(self, frame: bytes) -> None:
        await asyncio.to_thread(self._put, frame)

    async def finish(self) -> None:
        await asyncio.to_thread(self._put, None)
        await asyncio.to_thread(self.done.wait)
        if self.error is not None:
            raise self.error

    def abort(self) -> None:
        proc = self._proc
        if proc is not None and proc.poll() is None:
            proc.kill()
        try:
            self.queue.put_nowait(None)
        except queue.Full:
            pass
        self._thread.join(timeout=2)

    def _put(self, item: bytes | None) -> None:
        while True:
            if self.error is not None:
                raise self.error
            try:
                self.queue.put(item, timeout=0.2)
                return
            except queue.Full:
                if self.done.is_set():
                    if self.error is not None:
                        raise self.error
                    raise RuntimeError("ffmpeg segment encoder stopped before accepting a frame")


def _normalize_jpeg(jpeg: bytes) -> tuple[bytes, bool]:
    with Image.open(io.BytesIO(jpeg)) as image:
        if image.size == _STAGE_SIZE and image.mode == "RGB":
            return jpeg, False
        rgb = image.convert("RGB")
        if rgb.size != _STAGE_SIZE:
            rgb = rgb.resize(_STAGE_SIZE, Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        rgb.save(buffer, format="JPEG", quality=85)
        return buffer.getvalue(), True


def _frame_slices(n_frames: int, workers: int) -> list[range]:
    worker_count = max(1, min(int(workers), n_frames))
    base, extra = divmod(n_frames, worker_count)
    slices: list[range] = []
    start = 0
    for index in range(worker_count):
        count = base + (1 if index < extra else 0)
        if count <= 0:
            continue
        slices.append(range(start, start + count))
        start += count
    return slices


def _concat_and_mux(segments: list[Path], audio_wav: Path, out_mp4: Path) -> None:
    out_mp4 = Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if len(segments) == 1:
        video_path = segments[0]
    else:
        list_path = segments[0].parent / "concat.txt"
        lines = []
        for segment in segments:
            escaped = segment.resolve().as_posix().replace("'", r"'\''")
            lines.append(f"file '{escaped}'")
        list_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        video_path = segments[0].parent / "video_only.mp4"
        _run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_path),
                "-c",
                "copy",
                str(video_path),
            ]
        )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video_path),
            "-i",
            str(audio_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
    )


async def _load_stage(page: Any, stage_url: str, manifest_dict: dict[str, Any], errors: list[str]) -> None:
    try:
        await page.goto(stage_url, wait_until="load", timeout=60_000)
        await page.wait_for_function("() => typeof window.loadEpisode === 'function'")
    except Exception:
        _raise_page_errors(errors)
        raise
    _raise_page_errors(errors)
    ready = await _evaluate(page, "(m) => window.loadEpisode(m)", manifest_dict)
    _raise_page_errors(errors)
    if not isinstance(ready, dict) or not ready.get("ready"):
        raise RuntimeError(f"loadEpisode did not become ready: {ready!r}")
    box = await page.locator("#stage").bounding_box()
    if box is None or abs(float(box["width"]) - 1080) > 2 or abs(float(box["height"]) - 1920) > 2:
        raise RuntimeError(f"#stage bounding box is {box}, expected 1080x1920")


async def _encode_segment(
    page: Any,
    manifest_dict: dict[str, Any],
    frames: range,
    fps: int,
    seg_path: Path,
    stage_url: str,
    worker_index: int,
    worker_count: int,
    load_lock: asyncio.Lock,
) -> bool:
    errors: list[str] = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    print(
        f"  segment {worker_index + 1}/{worker_count}: "
        f"frames {frames.start}–{frames.stop - 1}",
        flush=True,
    )
    async with load_lock:
        await _load_stage(page, stage_url, manifest_dict, errors)
    encoder = _SegmentEncoder(_ffmpeg_segment_command(seg_path, fps))
    resized = False
    try:
        for offset, frame_index in enumerate(frames):
            if offset and offset % 240 == 0:
                print(
                    f"  segment {worker_index + 1}/{worker_count}: "
                    f"{offset}/{len(frames)} frames",
                    flush=True,
                )
            time_sec = frame_index / fps
            await _evaluate(page, "(t, mode) => window.renderAt(t, mode)", time_sec, "video")
            _raise_page_errors(errors)
            jpeg = await page.locator("#stage").screenshot(
                type="jpeg",
                quality=85,
                animations="disabled",
                scale="css",
            )
            _raise_page_errors(errors)
            jpeg, did_resize = _normalize_jpeg(jpeg)
            resized = resized or did_resize
            await encoder.push(jpeg)
        await encoder.finish()
    finally:
        if not encoder.done.is_set():
            encoder.abort()
    print(f"  segment {worker_index + 1}/{worker_count} encoded", flush=True)
    return resized


async def _encode_segments_async(
    manifest: TimelineManifest,
    seg_dir: Path,
    fps: int,
    workers: int,
    port: int,
) -> tuple[list[Path], bool]:
    from playwright.async_api import async_playwright

    n_frames = int(round(float(manifest.duration) * fps))
    if n_frames <= 0:
        raise RuntimeError("Episode duration produced zero frames")
    slices = _frame_slices(n_frames, workers)
    manifest_dict = manifest_to_dict(manifest)
    stage_url = f"http://127.0.0.1:{port}/stage/index.html"
    print(
        f"Encoding {n_frames} frames at {fps} fps across {len(slices)} worker(s).",
        flush=True,
    )
    load_lock = asyncio.Lock()
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(**_launch_kwargs())
        pages = []
        try:
            for _slice in slices:
                page = await browser.new_page(**_page_kwargs())
                page.set_default_timeout(60_000)
                pages.append(page)
            try:
                async with asyncio.TaskGroup() as tg:
                    tasks = [
                        tg.create_task(
                            _encode_segment(
                                page,
                                manifest_dict,
                                frames,
                                fps,
                                seg_dir / f"segment_{index:02d}.mp4",
                                stage_url,
                                index,
                                len(slices),
                                load_lock,
                            )
                        )
                        for index, (page, frames) in enumerate(zip(pages, slices))
                    ]
            except ExceptionGroup as group:
                raise group.exceptions[0] from group
            resized_flags = [task.result() for task in tasks]
        finally:
            for page in pages:
                await page.close()
            await browser.close()
    seg_paths = [seg_dir / f"segment_{index:02d}.mp4" for index in range(len(slices))]
    for path in seg_paths:
        if not path.is_file():
            raise RuntimeError(f"Missing encoded segment {path}")
    return seg_paths, any(resized_flags)


def _encode_demo(
    manifest: TimelineManifest,
    audio_wav: Path,
    out_mp4: Path,
    fps: int,
    workers: int,
) -> None:
    workers = int(workers)
    if workers <= 0:
        raise ValueError(f"workers must be positive, got {workers}")
    httpd, port = _serve_v2_root()
    try:
        with tempfile.TemporaryDirectory(prefix="v2seg_") as tmp:
            seg_paths, resized = asyncio.run(
                _encode_segments_async(
                    manifest,
                    Path(tmp),
                    fps,
                    workers,
                    port,
                )
            )
            if resized:
                print("Stage screenshots were resized to 1080x1920 before encode.", flush=True)
            _concat_and_mux(seg_paths, Path(audio_wav), Path(out_mp4))
    finally:
        _stop_server(httpd)


def _assert_probe(probe: dict[str, Any], fps: int, n_frames: int) -> None:
    if probe.get("width") != 1080 or probe.get("height") != 1920:
        raise RuntimeError(f"Encoded frame size is {probe.get('width')}x{probe.get('height')}")
    if probe.get("vcodec") != "h264":
        raise RuntimeError(f"Encoded video codec is {probe.get('vcodec')}, expected h264")
    if probe.get("acodec") != "aac":
        raise RuntimeError(f"Encoded audio codec is {probe.get('acodec')}, expected aac")
    if probe.get("pix_fmt") != "yuv420p":
        raise RuntimeError(f"Encoded pixel format is {probe.get('pix_fmt')}, expected yuv420p")
    probed_fps = float(probe.get("fps") or 0.0)
    if abs(probed_fps - fps) > 0.05:
        raise RuntimeError(f"Encoded fps is {probed_fps}, expected {fps}")
    expected = n_frames / float(fps)
    duration = float(probe.get("duration") or 0.0)
    if abs(duration - expected) > max(0.12, 2.0 / float(fps)):
        raise RuntimeError(
            f"Encoded duration {duration:.3f}s does not match {expected:.3f}s ({n_frames} frames)"
        )


def render_episode(
    slug: str,
    out_dir: Path | None = None,
    fps: int = 60,
    workers: int = 4,
    voice: str = DEFAULT_VOICE,
    provider: str = "kokoro",
) -> dict[str, Any]:
    """Build assets, write cover and QA stills, and encode ``demo.mp4``."""
    fps = int(fps)
    manifest, audio_wav, manifest_path = build_episode_assets(
        slug,
        out_dir=out_dir,
        fps=fps,
        voice=voice,
        provider=provider,
    )
    target = audio_wav.parent
    qa_path, cover_path = render_qa_sheet(manifest, manifest_path, target, safe_zones=False)
    video_path = target / "demo.mp4"
    _encode_demo(manifest, audio_wav, video_path, fps=fps, workers=workers)
    n_frames = int(round(float(manifest.duration) * fps))
    probe = probe_video(video_path)
    _assert_probe(probe, fps, n_frames)
    return {
        "slug": slug,
        "manifest": str(manifest_path),
        "audio": str(audio_wav),
        "voice": str(target / "voice.wav"),
        "video": str(video_path),
        "cover": str(cover_path),
        "qa_sheet": str(qa_path),
        "storyboard": str(target / "storyboard.md"),
        "probe": probe,
    }
