# Setup, Rendering & Verification Guide (`interview_videos/v4`)

## Run on a new machine

This skill folder is **100% self-contained** — it bundles the full `v4` Python engine, HTML/CSS/SVG stage, fonts, host portrait cutouts (plus the faceless Pivot-man stickman host), example episodes, and automated tests under `scripts/engine/interview_videos/v4/`.

### 1. System prerequisites
- **Python 3.11 or later**
- **`ffmpeg` and `ffprobe`** on `PATH` (used for H.264/AAC encoding, `-16 LUFS` two-pass loudness mastering, and output stream probing)

### 2. Install Python & browser dependencies
From this skill folder (in a virtual environment):

```bash
python -m pip install -r scripts/requirements.txt
python -m playwright install chromium
```

### 3. Choose a TTS provider
- **Free zero-GPU cloud TTS (`edge`, works everywhere out of the box):** pass `--provider edge` to `audit-frames` / `render`.
- **Optional offline neural TTS (`kokoro`, default):** install `kokoro` and `torch` (`python -m pip install kokoro torch`) to run local Kokoro-82M (`0.6*am_michael+0.4*am_puck`).

## Command Reference (run from `scripts/engine`)

Always execute commands from `scripts/engine` (or set `PYTHONPATH=/path/to/<skill-folder>/scripts/engine`):

```bash
cd scripts/engine

# 1. Verify math/algorithm oracle, SFX kinds, punctuation/zero-dash rules, and speech-sync
python -m interview_videos.v4.cli verify <slug>

# 2. Run the full automated unit + Playwright layout/SVG-text-overlap test suite
python -m pytest interview_videos/v4/tests/ -q

# 3. Generate cover.jpg + 3x3 qa_sheet.jpg with safe-zone overlays
python -m interview_videos.v4.cli audit-frames <slug> --safe-zones --provider edge

# 4. Interactive browser preview with timeline scrubber
python -m interview_videos.v4.cli preview <slug> --open --provider edge

# 5. Render full 1080x1920 60fps MP4 master (-16 LUFS, yuv420p)
python -m interview_videos.v4.cli render <slug> --fps 60 --workers 3 --provider edge
```

*(Omit `--provider edge` when Kokoro-82M is installed locally.)*

## Hard Quality Gates Before Delivery

1. **Verification:** `python -m interview_videos.v4.cli verify <slug>` exits `0` (`verify_payload`, `verify_episode_sfx_kinds`, `verify_script_punctuation`, `verify_speech_sync`).
2. **Geometry & SVG Text Audit:** `audit_frame_geometry` reports `violations == []` (`x in [44, 1036]`, `y in [170, 1520]`, `0` block overlaps, `0` `svg_text_overlap`, `0` `svg_text_clip`).
3. **Stream Spec:** Probed `demo.mp4` is `1080x1920`, `60.0 fps`, `yuv420p`, H.264/AAC, `61.0–75.0s`, `-16.0 LUFS` integrated (true peak `<= -1.0 dBFS`).
4. **Visual QA:** Inspect `output/<slug>/qa_sheet.jpg` and `cover.jpg` before presenting to the user.

## Transfer & Cache Hygiene

The engine caches synthesized TTS WAVs under `scripts/engine/interview_videos/v4/.cache/` and writes renders to `scripts/engine/interview_videos/v4/output/<slug>/`. Use a writable copy if your skills directory is read-only. Never commit `.cache/`, `output/`, `*.wav`, `*.mp4`, or credentials.
