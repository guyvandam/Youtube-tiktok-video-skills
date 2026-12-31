---
name: clip-video
description: >-
  Clip one finished public YouTube, Twitch VOD, or Kick VOD into honest 30–75 second
  vertical 1080x1920 60 fps TikTok/Shorts moments and save them locally under output/.
  Zero clips is allowed. Trigger whenever the user says "use 'clip-video'",
  "use clip-video", "clip-video", "clipping-videos", or asks to clip a
  YouTube/Twitch/Kick video link.
---

# clip-video (`clipping-videos`)

Self-contained pipeline for clipping finished public YouTube, Twitch VOD, and Kick VOD links into vertical `1080x1920` `60 fps` TikTok/Shorts clips.

See [SETUP.md](SETUP.md) for first-time environment setup.

**Before judging or editing any clip, read the source-of-truth docs:**
- [detection.md](references/detection.md)
- [style.md](references/style.md)
- [viral_packaging.md](references/viral_packaging.md)
- [verification.md](references/verification.md)

## Rules
- Work only inside this skill folder (`clip-video/`).
- Local tools only (`yt-dlp`, `ffmpeg`, `ffprobe`, `deno`, `faster-whisper`). Do **not** upload.
- Apply the exact same shared look (`references/style.md`) to every URL. Never invent a one-off look for a streamer, game, or platform.
- Honest clip length is **30–75 seconds** (use 61–75s only if the user explicitly requires TikTok Creator Rewards eligibility). **Never pad.**
- Signals nominate and rank (`WORK/review.json` is sorted highest score first); the keep decision is the 10-item keep checklist in `references/detection.md` judged by watching the picture and hearing the audio. `WORK/prefill.json` holds advisory mechanical flags only (`speech_gap_s` is not `dead_middle_s`).
- Zero clips is a valid, successful scan.

## YouTube Cookies
- `yt-dlp` automatically uses `cookies.txt` inside this skill folder if present and non-empty, or the path in `YTDLP_COOKIES`, or `--cookies "<PATH>"` passed to `tools/run.py`.
- Never read, print, or commit `cookies.txt`.
- If a run stops with a YouTube sign-in / missing-cookies / rejected-cookies error, stop immediately and ask the user to add or refresh `cookies.txt`.

## Run Workflow

Run all commands from the `clip-video/` directory (on Windows PowerShell 5.1, use `;` rather than `&&`):

1. **Validate** the link against `tools/validate.py` rules. Stop on live, private, login-required, podcast, sports, or non-English speech.
2. **Start (ingest + scan + score + prefill):**
   ```bash
   python tools/run.py --url "<URL>" --stage start
   ```
   Optional `--folder "<NAME>"`. Writes `WORK/candidates.json`, `WORK/review.json` (score-descending watch order), and `WORK/prefill.json` (including AutoClip-baseline `opening_hook` scores, `interruptions`, and `suggested_segments`).
3. **Judge every candidate** in watch-order priority using `WORK/transcript_map.txt` (full-video narrative beat map), `WORK/review.json`, `WORK/prefill.json`, the picture, audio, the Clip-4 Viral Gold Standard, AutoClip-baseline Hook-First + closure rules, and the 10-item keep checklist in `references/detection.md`. **Clip count is uncapped (`0` to `N`)**—never artificially stop at 4 and never pad up to 4. Walk from each peak to the **honest beat** before judging. Check `WORK/prefill.json` (`opening_hook`, `speech_density_wps`, `escalation_score`, `cut_guidance`, `interruptions`, `suggested_segments`, `tight_segments`): use tight micro-cuts (`2.5–8s` pauses/TTS, `0.15s` edge padding, zero artificial stop) inside one continuous beat, and only use macro-jumps (`>12s`) for strict Setup→Payoff pairs. Write specific per-candidate keep/drop reasoning (naming failed checklist items, never bulk copy-pasted drops) to `WORK/notes.txt` and matching `keep` / `why` fields in `WORK/review.json`.
4. **Export each keep:**
   ```bash
   python tools/run.py --url "<URL>" --stage finish-keep --work "<WORK>" --output "<OUTPUT>" --index N --start START --end END --layout LAYOUT --hook-title "VIRAL HOOK TITLE WITH EMOJI 😭" --hook-duration 5.0 --cover-words "1 TO 4 WORDS" --copy-json "<COPY.json>"
   ```
   - **Multi-segment jump-cutting (`--segments`):** Pass `--segments "s1-e1,s2-e2,..."` to cut out dead silence, stalled waiting, loading, filler tangents, or TTS/alert interruptions and stitch the relevant subsections into one tight, seamless arc; captions auto-remap to stitched clip-local time. Do **not** macro-jump `>12s` whenever one continuous sub-segment is already `>= 28–30s` (`validate_segment_coherence()` warns loudly).
   - **Viral timed hook banner (`--hook-title`):** Renders a TikTok-native per-line tight white pill (`~62 px` chunky display text with absurd mixed-scale crimson emphasis on `*starred*`/ALL-CAPS/impact words, subtle tilt, and native full-color emojis via `--hook-style absurd`, or uniform via `--hook-style classic`) positioned in the viewer's eye-line near the seam for the first ~5 seconds (`--hook-duration`, default `5.0`), following the Split-Task Rule & open-loop templates in `references/viral_packaging.md`. Omit `--title` (or leave `""`) when using `--hook-title` alone.
   - **Inline red emphasis captions (`--red-phrases`):** Pass `--red-phrases "phrase 1|phrase 2|phrase 3"` (optional, up to 3 key rage/viral sub-sentences) to render crimson highlight boxes + crisp white bold text **inline horizontally side-by-side** on the exact same caption line as yellow captions (never scattered randomly or tilted). If omitted, automatic phrase-level scoring selects up to 3 peak sub-sentences and filters out stopword-only lines (`on`, `the`, `it`).
   - **Per-clip YuNet temporal facecam, mixed-mode switching & bottom focus framing:** Omit `--layout` (or pass `gameplay_stack`) to run single-pass per-clip YuNet ONNX + 40th-percentile temporal Sobel tracking (`analyze_clip_layout()` at `2.0 fps` with `0.25s` transition refinement). Automatically locks onto the dominant streamer quadrant, switches per-segment between `split_stack`, `fullscreen_face`, and `fullscreen_screen` (black divider bar strictly on `split_stack`, mode-aware caption Y `722` vs. `1280`, never self-stacking), keeps the top `1080×768` panel chin-safe and face-centered, centers the bottom `1080×1152` panel on active screen saliency with hard webcam/chat exclusion (`compute_bottom_focus_crop()` — zero zoomed-webcam bleed), guarantees video/cover parity (`export_clean_frame()`), and prints advisory `audit_clip_framing()` checks to `stderr`.
   - **Two-pass high-accuracy STT:** Pass 1 (`scan.py`) uses multilingual `small` (`vad_filter=True`, `beam_size=2`, dynamic `initial_prompt`) so non-English streams still stop cleanly. Pass 2 (`finish-keep`) always re-transcribes every kept clip with `medium.en` (`beam_size=5`, `word_timestamps=True`, `initial_prompt`) plus conservative slang normalization, unless `--captions-json` is explicitly supplied.
   - **Viral copy (`<COPY.json>`):** Optimize TikTok caption (SEO keywords + comment-bait question + 3–5 niche hashtags, no `#viral`/`#trending`), YouTube Shorts title (front-loaded <= 55 chars + 1 emoji, no spoiler), and YouTube description (SEO summary + comment prompt + `#shorts`) per `references/viral_packaging.md`.
   - Covers are automatically extracted from a clean captionless/titleless mid-clip frame and styled with `#080808` ALL-CAPS Impact on a padded `#F0B429` amber bar.
   - An optional small original-creator source credit (`YOUTUBE.COM/@HANDLE`, `TWITCH.TV/CHANNEL`, or `KICK.COM/CHANNEL`) is rendered beneath the title/top area automatically from URL/metadata.
   - Optional `--captions-json "<CAPTIONS.json>"` (source timestamps; auto-converted to clip-local / stitched time). Omit to run Pass-2 `medium.en` transcription automatically.
5. **Verify each finished export** (opening hook banner, any segment splice, first 3s, middle, last 3s, cover, captions, wide result-screen crop, copy, swearing rules, and `review.json` / `notes.txt` parity) against `references/verification.md`. Recut once or drop on failure.
6. **Finish (publish analysis & clean working media):**
   ```bash
   python tools/run.py --url "<URL>" --stage finish --work "<WORK>" --output "<OUTPUT>" --kept-count N
   ```
   `--stage finish` requires `--kept-count`. For zero clips, pass `--kept-count 0 --reason "..."`. Finish publishes analysis files (including `review.json` and `prefill.json`), writes `analysis/run-note.txt`, and deletes working media.
7. **Optional staging for an external uploader:**
   If you use a separate uploader hub (such as `video-uploader-hub`), copy each kept clip (`clip_0N.mp4`, `clip_0N.txt`, `clip_0N.jpg`) into its own subfolder. Keep the exact field headers in `clip_0N.txt` (`TikTok caption:`, `YouTube title:`, `YouTube description:`, `Hashtags:`, `Why this clip:`) so downstream uploaders parse multi-line copy cleanly.

Legacy stages still work: `--stage ingest`, `--stage scan`, `--stage cut`, `--stage edit`, `--stage package`.

Each stage prints `runtime: Ns` when the command finishes.
