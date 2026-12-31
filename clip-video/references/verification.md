# Verification

Watch the export, the first 3 seconds, and the last 3 seconds.

Check duration 30–75 seconds, `1080×1920`, 60 fps, layout, title, captions, cover, copy, swearing rules, and whether the story still stands alone.

Check the export against `references/style.md`. If the source is IRL or has no separate screen, the export should fill the vertical frame. If the source shows a game or other screen plus a facecam, the top 40% should be the streamer reaction and the bottom 60% should be the gameplay. Both panels should stay centered, with a thin black seam between them. The same full frame must not appear twice. The title, captions, amber highlight, cover, and post copy should follow the shared style, not a one-off look. The kept window should still pass the keep checklist in `references/detection.md`. Captions should be large ALL-CAPS words with an amber bar behind the word being spoken, fully covering that word, timed to speech, and absent during silence.

Also verify before running `--stage finish`:

- **Clean cover:** `clip_XX.jpg` uses a clean, layout-cropped frame with no burned-in title or speech captions, 1–4 honest ALL CAPS words in `#080808` on a padded `#F0B429` amber bar (never a white box), clear of the face and any `gameplay_stack` seam.
- **Wide result-screen crop:** If the clip ends on a wide result screen or scoreboard, there is no mid-clip letterboxing and the key outcome remains readable inside the 9:16 crop.
- **NPC double-caption clutter:** Burned captions do not clutter or collide unnecessarily with in-game NPC subtitles.
- **Source credit:** If shown, it is the small `#F4EFE4` ~78% opacity original-creator credit centered under the title underline, with no platform logos or clip-page watermarks.
- **Timed hook banner (`--hook-title`):** Appears cleanly at `t=0s` as a TikTok-native per-line tight white pill with chunky bold text (absurd mixed-scale crimson emphasis + subtle tilt by default) and color emojis in the eye-line above the seam/captions, and disappears cleanly after `--hook-duration` (default 5s).
- **Dynamic zoom, mixed-mode switching & bottom focus framing (`gameplay_stack`):** Verify per-clip YuNet + temporal Sobel tracking (`analyze_clip_layout()`) locks onto the streamer's quadrant, centers the top panel (`1080×768`) with chin/headroom safety (`eyes` in upper `35%–42%`, zero chin clipping, zero chat/IDE bleed), switches cleanly between `split_stack`, `fullscreen_face`, and `fullscreen_screen` (never self-stacking, never drawing a black divider bar on fullscreen segments, and placing captions at `y=722` on `split_stack` vs. `y=1280` on `fullscreen_*`), frames the bottom panel (`1080×1152`) on the active screen focus via `compute_bottom_focus_crop()` with zero webcam/chat overlap even during punch-in zooms, and keeps `export_clean_frame()` covers 100% consistent with the video. Review any advisory `audit_clip_framing()` warnings printed to `stderr`.
- **Inline red captions (top 2–3 viral sub-sentences):** Verify red emphasis captions appear **inline side-by-side** at the exact same caption line as yellow captions (no random screen coordinates, no `\frz` tilt), restricted strictly to the top 2–3 viral/rage sub-sentences (never random stopwords like `on`, `the`, `it`).
- **Pass-2 STT accuracy:** Verify slang, streamer names, and technical terms (e.g. `low-key though`, `slop`, `Claude Code`) are accurately transcribed by Pass-2 `medium.en` re-transcription.
- **Multi-segment stitch (`--segments`) & coherence:** If dead silence, stalls, tangents, or interruptions (TTS donations, alerts) were cut out, verify every splice point has clean audio/video continuity, zero unresolved `validate_segment_coherence()` macro-jump warnings, and captions stay synced in clip-local time after each cut.
- **Viral copy lint:** Run `validate_viral_copy` checks (YouTube title front-loaded <= 60 chars recommended / <= 100 hard max, 3–5 focused hashtags without `#viral`/`#trending`, `#shorts` present, zero swears).
- **Uncapped review & parity:** `WORK/review.json` (`keep`/`why` fields) matches `WORK/notes.txt` for every candidate, with specific per-candidate drop reasons (no bulk copy-pasted drops) and no artificial 4-clip cap.

A failed clip is recut once, then dropped.

After success keep clips, covers, `.txt` copy, transcript and captions, candidate log, and why notes. Delete proxy, high-res windows, fragments, and other working media.

## Tool limits

- `yt-dlp` was updated to `2026.12.12`. `kick:vod` now lists formats for a current public Kick VOD.
- Expired Kick VODs still return `NOT_FOUND`.
- Deno `2.9.9` is installed as the free YouTube JavaScript runtime. Ingest and cut pass `--js-runtimes deno` when Deno is on PATH, or `--js-runtimes deno:<winget path>` when the WinGet Deno binary exists but PATH is stale.
- `yt-dlp-ejs` `0.9.0` is installed in the same Python environment as `yt-dlp`. After that install, a metadata/format check of a public YouTube video no longer printed the missing challenge-solver warning.
- Whisper uses CUDA `float16` when a GPU is detected. If CUDA is missing or fails to load, it falls back to CPU `int8`.
