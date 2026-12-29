---
name: generate-interview-videos
description: >-
  Orchestrates a 3N batch of studio-grade v4 interview Shorts (N quant,
  N finance, N LeetCode; 61-75s, 60fps, 1080x1920, -16 LUFS) by
  following the three v4 track skills, stops for user review, selectively
  revises only named videos, and uploads approved files into per-track
  Drive folders. Use when the user asks for a batch of interview videos,
  a mix of quant, finance, and LeetCode, or names
  generate-interview-videos.
disable-model-invocation: true
---

# Orchestrate `v4` Interview Videos (`3N` Batch Hub)

Read [setup & rendering](references/rendering.md) and [Drive delivery](references/drive.md), and follow the three standalone `v4` track skills (each bundles its own engine under `scripts/engine/interview_videos/v4/`, as does this hub folder). Do NOT invent a fourth track or bypass any verification gate:

- `../generate-interview-quant-video/SKILL.md`
- `../generate-interview-finance-video/SKILL.md`
- `../generate-interview-leetcode-video/SKILL.md`

---

## 1. Batch Sizing & Sequential Execution

1. Ask for `N` if the user did not specify a positive integer. Total batch size is **`3N`**: for each `i` from `1` to `N`, produce:
   1. One **Quant** episode (`track="quant"`) — rotating across all 9 archetypes with physical multi-trial motion & step-synced scoreboards
   2. One **Finance** episode (`track="finance"`) — 100% speech-synced zero-ghost reveals & native live chart outro morphing
   3. One **LeetCode** episode (`track="coding"`) — `>= 4/5` viral rubric topic, physical realism & spoiler-free full problem illustration
   in that order.
2. **Diversity & Shared Quality Standards Across `N`:**
   - **Host Face Option (Quant & Finance):** Default to the faceless Pivot-man host (`host_persona="pivot_quant"` for Quant, `host_persona="pivot_finance"` for Finance). If the user explicitly asks for `"with face"` / `"expressive face"`, switch to `host_persona="quant"` / `"finance"`. If the user asks for `"without face"` / `"faceless"` (or does not specify), use `"pivot_quant"` / `"pivot_finance"`. LeetCode (`track="coding"`) always uses `has_host=False, host_persona=None`.
   - **On-the-Run Reveals (Zero Premature Question/Option Spoilers):** Never show the question or answer options before they are spoken; wire `subtitleBeat`, `setupBeat`/`questionBeat`, and `promptBeat`/`optionsBeat` (`revealBeats`) so prompts and buttons animate in live as narrated.
   - **Universal Zero-Overlap Contract:** Every track MUST pass `audit_frame_geometry` with `violations == []` — covering `[data-box]` safe zones, pairwise block overlaps, AND internal SVG `<text>` overlaps (`svg_text_overlap`) and clipping (`svg_text_clip`).
   - Rotate archetypes, firms, and visual primitives across iterations `1..N` using `scripts/engine/interview_videos/v4/idea_log.py` (`fingerprint_episode`, `already_used`, `append_idea`) so no two videos in the batch share an archetype or opening firm hook.
   - Prefer the **positive firm-challenge hook** (`~70–80%`: `"{Firm} says that if you can solve this {problem}, you can work with us."`), using the negative framing only occasionally (`~20–30%`).
   - Enforce **zero-tolerance dash rules** (`-`, `--`, `—`, `–` banned outside compound alphabetic words like `trade-off`) and **TTS phonetic clarity (anti-slur)** on every spoken cue.
3. **One Slug at a Time:** For every slug, complete the full `v4` gate sequence before starting the next render:
   - Author `scripts/engine/interview_videos/v4/episodes/<slug>.py` with pluggable `verify_payload(payload)` and register in `episodes/__init__.py`.
   - From `scripts/engine`, run `python -m pytest interview_videos/v4/tests/ -q` and `python -m interview_videos.v4.cli verify <slug>` (verifying math/algorithm oracle, SFX kinds, `verify_script_punctuation`, and `verify_speech_sync`).
   - Run `python -m interview_videos.v4.cli audit-frames <slug> --safe-zones` and confirm `audit_frame_geometry` reports `violations == []`.
   - Render sequentially (NEVER run two `cli render` jobs concurrently):
     ```powershell
     python -m interview_videos.v4.cli render <slug> --fps 60 --workers 3
     ```
   - Confirm probed duration is **`61.0–75.0s`** (`1080×1920`, `60.0fps`, `-16 LUFS`).
   - Write `caption.txt` (TikTok caption) and `youtube.txt` (line 1 = Shorts title, blank line, then description) beside `scripts/engine/interview_videos/v4/output/<slug>/demo.mp4`.

---

## 2. Mandatory Review Gate & Selective Revision Loop

- Do **NOT** upload and do **NOT** ask for a Drive folder until every video in the `3N` batch is rendered and reviewed.
- When all `3N` videos finish, present every `scripts/engine/interview_videos/v4/output/<slug>/demo.mp4` path grouped by track (`Quant`, `Finance`, `LeetCode`), along with each video's duration, archetype, and animated outro twist.
- **STOP and wait for user comments.**
- Apply changes **ONLY** to the specific slugs the user names:
  - Re-verify (`pytest` + `cli verify <slug>` + `audit-frames` + `audit_frame_geometry`) and re-render **ONLY** when visuals or spoken narration change.
  - A caption, title, or description edit rewrites `caption.txt` / `youtube.txt` directly without re-rendering.
- Show the updated videos again and repeat until every video in the batch has explicit user approval (`"approved"`, `"looks good"`, or `"ship it"`).

---

## 3. Optional Google Drive Delivery (Post-Approval Only)

1. Once all `3N` videos are explicitly approved, ask for the parent Drive folder if you do not already have it.
2. Upload each track's approved files (`demo.mp4`, `cover.jpg`, `qa_sheet.jpg`, `storyboard.md`, `caption.txt`, `youtube.txt` — NEVER `.wav`, tokens, or fonts) into its track subfolder:
   - Quant -> `<parent>/quant`
   - Finance -> `<parent>/finance`
   - LeetCode -> `<parent>/leetcode`
3. Follow the Drive/rclone procedure in the track skills (`rclone listremotes`, `rclone lsjson <remote>: --dirs-only --recursive`, `rclone copy --immutable --checksum`, `rclone check --one-way`). Create a missing subfolder ONLY after the user explicitly agrees.
4. Report the three destination paths and uploaded file counts. Leave all local files in place.
