# Viral Packaging (TikTok & YouTube Shorts)

Every kept clip is packaged to win the first 20–60 minute algorithmic seed test on both **TikTok** and **YouTube Shorts**.

Both platforms operate as **interest-graph search engines** driven by five core ranking signals:

1. **Viewed vs. Swiped-Away Rate (First 1–3 seconds):** The #1 gatekeeper. If viewers swipe in the first 2 seconds, distribution stops immediately.
2. **Average Percentage Viewed (APV) & Replays/Loops:** Cutting dead air and mid-clip interruptions keeps retention high through the payoff.
3. **Shares (DM sends) & Saves:** The heaviest viral breakout multipliers.
4. **Comment Velocity:** Debate questions and polarizing reactions in the caption drive early comments.
5. **Text & Audio SEO Indexing:** Both platforms index spoken audio, on-screen text, titles, descriptions, and hashtags to match the clip to the right interest pool.

---

## 1. On-Screen Hook Title Banner (`--hook-title`, First 4–6 Seconds)

Pass `--hook-title` (default `--hook-duration 5.0`) to render a high-contrast rounded white pill banner with bold dark text and native full-color emojis for the opening seconds, modeled on viral streamer clip formats (145k–2.2M+ view references).

### Rules for Writing `--hook-title`

- **Split-Task Rule:** Never repeat the first spoken sentence verbatim. The audio delivers emotion/chaos; the hook banner gives a stranger instant context and an **open loop** (especially for sound-off scrollers).
- **Length:** 6–14 words (under 95 characters) so a viewer reads it in under 2 seconds.
- **Tone & Absurd Emphasis (`--hook-style absurd`, default):** Conversational, punchy, slightly absurd or chaotic — honest to the clip, **never spoiling the payoff**. Wrap 1–2 absurd/impact words in `*asterisks*` or ALL CAPS (e.g. `xQc told his AI to *MELT* his PC then immediately panicked 😭`) so they pop at `1.24×` size in crimson-red inside the chunky white pill with a subtle chaotic tilt. Pass `--hook-style classic` only if uniform styling is explicitly requested.
- **Strategic Emoji Anchor:** End with **1–2 high-contrast expressive emojis** that signal the emotional tone:
  - `😭` / `💀` — hilarious fail, unhinged rant, disbelief
  - `😤` / `🔥` — intense lock-in, hype, clutch, cooking
  - `🤯` — insane glitch, unexpected twist, crazy result
  - `👀` — curiosity gap, subtle reveal
- **No Swears:** Keep public on-screen hook titles free of raw swears.
- **No Redundant Clutter:** When using `--hook-title` as the viral opening banner, leave `--title ""` empty (or use a very short label only if explicitly desired) so the timed hook card stays clean and disappears after ~5 seconds.

### Proven Hook Title Templates

- `[Streamer] tried [absurd/high-stakes action] and immediately lost it 😭`
- `[Streamer] started [unusual setup] and is already pushing limits 😭`
- `[Streamer] told [AI/game/person] to lock in and it went off the rails 😤`
- `Wait until you see what happens when [Streamer] asks [tool/person] for ONE thing 💀`
- `[Streamer] really thought [expectation] was going to work 🤯`

---

## 2. TikTok Caption Formula (`tiktok_caption`)

TikTok indexes the caption for **TikTok SEO** while using it to trigger comments and shares.

### Structure

1. **Line 1 — Punchy Hook + Search Keywords + 1 Emoji:** Name the streamer, the specific game/tool/AI model, and the absurd tension in 1 short sentence.
   - Example: `xQc really told Claude to lock in on his Roblox map 😤`
   - Example: `xQc tried voice-prompting AI to build a game and completely broke 💀`
2. **Line 2 — Comment-Bait / Debate Question (Optional but high leverage):** Give viewers an effortless reason to comment in the first 60 minutes.
   - Example: `Genius prompt or worst dev alive?`
   - Example: `Would you actually play this game?`
3. **Hashtags (3–5 Focused Tags):**
   - 1 streamer/creator tag (e.g., `#xqc`)
   - 1–2 specific topic/game/trend tags (e.g., `#vibecoding #claude #ai` or `#valorant`)
   - 1 niche community tag (e.g., `#twitchclips` or `#gamingclips`)
   - **Avoid dead spam tags:** Never waste slots on `#viral`, `#trending`, `#foryoupage`, `#explorepage`, or `#blowthisup`. They dilute algorithmic categorization.

---

## 3. YouTube Shorts Title Formula (`youtube_title`)

- **Hard limit:** <= 100 characters (emojis count as 2).
- **Mobile safe zone:** **Front-load the hook in the first 40–55 characters** so mobile feeds never truncate the punch.
- **Formula:** `[Streamer] + [Crazy/Curiosity Moment] + [1 Emoji]` — zero spoilers, zero swears.
- Examples:
  - `xQc Tells Claude To Lock In On His Game 😤`
  - `xQc Loses It Voice-Prompting AI To Build A Game 😭`
  - `xQc Fires GPT-6.3 Mid-Stream Then Immediately Regrets It 💀`

---

## 4. YouTube Shorts Description Formula (`youtube_description`)

YouTube Shorts has an independent search index that reads the description heavily.

### Structure

1. **Sentences 1–2 (Natural SEO Summary):** Describe what happens in the clip using exact searchable terms (streamer name, game/model/tool name, core conflict) **without giving away the ending**.
2. **Sentence 3 (Engagement Prompt):** One short question inviting comments.
3. **Bottom Line (Hashtags):** 3–5 relevant hashtags including `#shorts`, the streamer tag, and 2–3 topic/game tags.

### Example

```text
xQc tries voice-prompting an AI to build a custom cheese wheel game live on stream and loses it when the model refuses to listen. Would you let AI code your game like this?

#shorts #xqc #ai #vibecoding #gaming
```

---

## 5. Pre-Export Lint Check

Run `tools.copycheck.validate_viral_copy(copy_fields, hook_title=hook_title)` to catch:
- YouTube titles over 60 chars (mobile truncation risk)
- Hashtag counts outside 3–6 or spam tags (`#viral`, `#trending`, `#foryoupage`)
- Missing `#shorts`
- Overly long (> 95 chars) or profane hook titles
