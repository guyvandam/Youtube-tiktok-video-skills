# Style

Use this same clip system for every URL. Do not invent a one-off look for a streamer, game, or platform.

## Layout

Choose layout from the source, not from the channel name:

- IRL, or any clip with no separate on-screen game or display: `irl_fill`. Fill the vertical frame with the source picture.
- Gaming, coding, AI, or react streams with a corner facecam overlay and a game or other screen (including `"edited"` screen videos with a corner webcam): `gameplay_stack`. Put the streamer reaction in the top 40% (`1080×768`) and the screen/gameplay in the bottom 60% (`1080×1152`). Track the streamer per-clip with OpenCV YuNet ONNX + 40th-percentile temporal Sobel border snapping (`analyze_clip_layout()` at `2.0 fps` with `0.25s` transition refinement): lock onto the dominant streamer quadrant (corners + `ML`/`MR`/`TC`/`BC` edges, plus borderless/green-screen fallback), anchor the top panel vertically at `fy + 0.56*fh` (eyes in upper `35%–42%`, full head + chin safety, bounded `1.0×–1.35×` sub-crop zoom inside wide webcams), and frame the bottom panel with hard-exclusion saliency (`compute_bottom_focus_crop()` with `W_padded` + chat exclusion, 2D integral-image Focus Energy Map, bounded `<= 1.22×` modal zoom, and zero webcam overlap—even during editor punch-in zooms). Per-segment mode switching (`split_stack`, `fullscreen_face`, `fullscreen_screen`) draws the thin black divider bar strictly inside `split_stack` segments (never on fullscreen segments), never stacks a fullscreen cam on itself, and never silently downgrades `gameplay_stack` when a facecam exists in the clip.
- Gaming with a screen and no facecam: `gameplay_crop`. Fill the vertical frame with the gameplay, centered on the action.
- Just Chatting: `chat_face`. Fill the vertical frame with the speaker.
- Edited videos: `edited_fill`. Fill the vertical frame with the source picture.

Keep source chat only if it stays readable and does not cover the action. For wide result screens or scoreboards, keep center-cropped fill as the single default across every URL—do not switch to mid-clip letterboxing. End on a readable visual payoff inside the crop, or drop the clip if the payoff disappears off the sides. Do not add a chat replay, clip-page logo, clip-page handle, watermark, platform logo, or end card. A small original-creator source credit (`YOUTUBE.COM/@handle`, `TWITCH.TV/channel`, or `KICK.COM/channel`) may sit centered directly under the title underline in `#F4EFE4` at ~78% opacity across all layouts. End on the payoff or reaction.

## Shared look

Every layout uses the same type, color, and caption system.

- Signature color: amber `#F0B429`
- Title: Impact, about 76 px, cream `#F4EFE4`, black outline, short amber underline
- Captions: Impact, about 88 px, ALL CAPS, cream `#F4EFE4`, thick black outline
- Spoken word: black letters on an amber bar that fully covers the word, with padding above and below
- On a stacked clip, draw a thin black seam between the camera and the game. Amber stays on the spoken-word bar and the short title underline

## Title & Viral Hook Banner

Two title modes are supported under the shared look:

1. **Viral Timed Hook Banner (`--hook-title`, recommended default for viral clips):**
   - Pass `--hook-title "xQc told his AI to *MELT* his PC then immediately panicked 😭"` (default `--hook-duration 5.0`, `--hook-style absurd`, optional `--hook-style classic`) with `--title ""`.
   - Renders a TikTok-native **per-line tight white pill** (`#FFFFFF` hugging each line's exact width with rounded corners, no outer box/shadow) with chunky display typography (`~62 px`), **absurd mixed-scale crimson-red emphasis** (`1.24×` scale in `#D91E18` on `*starred*`, ALL-CAPS, or dramatic impact words), subtle playful tilt (`-1.4°`), and **native full-color emojis** (`😭`, `😤`, `💀`, `🤯`, `🔥`), positioned in the viewer's natural eye-line (just above the caption band/seam on `gameplay_stack`, upper-middle on full-frame layouts), then disappears cleanly after the opening seconds.
   - Follow the **Split-Task Rule** and open-loop hook templates in [viral_packaging.md](viral_packaging.md). Keep it honest. Do not spoil the payoff. No swears.
2. **Permanent Top Title (`--title`):**
   - Burn a short ALL CAPS on-screen title—ideally 2–5 short words so it stays at ~76 px without shrinking—that names the moment. Keep it honest. Do not spoil the payoff. On a stacked clip, put the title at the top of the reaction panel, clear of the face. On a full-frame clip, put the title near the top safe area.

The streamer or channel name belongs in the post copy (and naturally fits inside conversational `--hook-title` banners). The permanent ALL CAPS `--title` can omit the name when the hook is clearer without it.

## Source credit

When included, render a small 24 px uppercase original-creator credit (`YOUTUBE.COM/@handle`, `TWITCH.TV/channel`, or `KICK.COM/channel`) in `#F4EFE4` at ~78% opacity with a thin dark outline, centered directly under the amber title underline across all layouts. Do not add platform logos, clip-page handles, or clip-page watermarks.

## Captions

Burn speech captions when speech carries the clip, reflecting the speech that drives the beat. Avoid double-captioning in-game NPC subtitles when that clutters the frame. Show one to three words at a time, timed to the speech, and hide them in silence. The amber bar must follow the word currently being spoken and cover the full letterforms.

On a stacked clip, place captions just above the black seam between the camera and the game (`y=722`), so the divider does not cut through the letters. On a full-frame clip (or on `fullscreen_face` / `fullscreen_screen` segments inside a mixed-mode clip), place them around the lower-middle safe area (`y=1280`). Mask strong caption swears as `F*CK`. Keep spoken swears in the audio.

**Inline Phrase-Level Red Captions (Top 2–3 Viral Sub-Sentences):** Reserve red emphasis captions strictly for the **top 2–3 key rage/viral sub-sentences** (via `--red-phrases "phrase 1|phrase 2|phrase 3"` override or phrase-level voice-band + formant automatic scoring that filters out stopword/filler-only lines like `on`, `the`, `it`). Render red captions **inline side-by-side** on the exact same horizontal caption line as yellow/amber captions (never scattered at random screen coordinates or tilted with `\frz`), using a crimson highlight box (`#E82020`), crisp bold white text (`#FFFFFF`) with thick black outline, and a subtle in-place non-tilted scale pop (`116% → 104%`).

**Two-Pass High-Accuracy STT:** Pass 1 (`scan.py`) runs multilingual Whisper `small` (`vad_filter=True`, `beam_size=2`, dynamic streamer/title `initial_prompt`) so non-English streams are still rejected cleanly. Pass 2 (`finish-keep`) always re-transcribes every kept 30–75s clip with Whisper `medium.en` (`beam_size=5`, `word_timestamps=True`, `initial_prompt`) plus conservative post-normalization for unambiguous ASR slips (e.g., `"low-key though"`, `"Claude Code"`).

## Post copy

Write `clip_XX.txt` for every keep following the full algorithm-optimized playbook in [viral_packaging.md](viral_packaging.md). Make the copy specific to that clip, and keep the same rules every time:

- TikTok caption: Line 1 punchy curiosity/emotion hook + natural SEO keywords (streamer + game/tool/topic) + 1 emoji; optional Line 2 debate/comment-bait question; 3–5 focused niche hashtags (avoid dead spam tags like `#viral`, `#trending`, `#foryoupage`)
- YouTube title: at most 100 characters (front-load the hook in the first 40–55 characters to prevent mobile truncation), name the streamer and the crazy/curiosity moment + 1 emoji, no spoiler
- YouTube description: 1–2 natural SEO sentences describing what happens in the window without giving away the ending, a short comment prompt, and 3–5 hashtags including `#shorts`
- Hashtags: 3–5 focused tags (streamer/channel, specific topic/game, niche community, and `#shorts`)
- Why this clip: the honest beat a stranger can retell (and note any excised interruption segments)

Do not add a subscribe or follow bumper. Do not invent drama, quotes, or outcomes that are not in the window. Public copy stays free of swears.

## Cover

Extract the cover from a clean, layout-cropped frame without burned-in title or speech captions (keep the thin black seam on `gameplay_stack`). Use a reaction face or stake object from the clip. Add 1–4 honest ALL CAPS words in Impact (`#080808` black ink on a padded `#F0B429` amber bar, matching the shared look—never a white box) placed in the lower-middle safe area, clear of the face and seam. No swears.

## Export

Export `1080×1920` 60 fps. Upscale or convert fps if needed.
