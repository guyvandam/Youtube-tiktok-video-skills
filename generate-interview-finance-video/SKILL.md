---
name: generate-interview-finance-video
description: >-
  Invents, verifies, renders, revises, and optionally uploads original
  60fps Finance interview Shorts (61-75s, 1080x1920, -16 LUFS) across 6
  Wall Street visual archetypes using the interview_videos/v4 engine. Use
  when the user asks for a finance interview video, names
  generate-interview-finance-video, or asks for N finance videos.
disable-model-invocation: true
---

# Generate an Interview Finance Video (`v4`)

This skill is **100% self-contained**: its bundled engine lives at `scripts/engine/interview_videos/v4/` inside this skill folder. Read [setup & rendering](references/rendering.md) (install `scripts/requirements.txt` + Playwright Chromium, `ffmpeg`/`ffprobe` on `PATH`, and pass `--provider edge` if Kokoro-82M is not installed locally) and [Drive delivery](references/drive.md). Run all `python -m ...` commands from `scripts/engine`.

Count defaults to `1`. If the user specifies `N`, generate `N` distinct Finance episodes, one slug at a time. Never edit existing flagship demos unless the user explicitly asks to revise them.

---

## 1. Output & Technical Contract

- **Video:** `1080×1920` (9:16), `60.0 fps`, `yuv420p` (`bt709`), H.264 + AAC, duration **`61.0–75.0s`** (`155–185` spoken words).
- **Audio:** `-16.0 LUFS` integrated, true peak `<= -1.0 dBFS`, Kokoro-82M (`0.6*am_michael+0.4*am_puck`, provider `kokoro`) or Edge-TTS fallback.
- **Stage & Safe Zones:** Warm espresso editorial backdrop with animated host (`has_host=True`, `floorY = 1480`). Every visible `[data-box]` MUST satisfy `x >= 44`, `x + w <= 1036`, `y >= 170`, `y + h <= 1520` with **`0` pairwise overlaps**, **`0` `svg_text_overlap`**, and **`0` `svg_text_clip`** (verified by `audit_frame_geometry`).
- **Host Face Option (Default: Without Face):**
  - **Without face (DEFAULT — Pivot-man):** Set `host_persona="pivot_finance"` whenever the user asks for `"without face"` / `"faceless"` / `"pivot"`, or does not specify a face preference.
  - **With face (OPT-IN — Expressive Illustrated Host):** Set `host_persona="finance"` ONLY when the user explicitly requests `"with face"` / `"expressive face"` / `"illustrated face"`.
- **Host Positioning:** Default `host: { x: 215, scale: 1.0, facing: 1 }` on lower-left so right-side panels (`x=400..405`, `width=605..610`, `y=960..970`) sit cleanly beside the host without overlapping.
- **Selective Pointer Stick:** Enable matte-gold `pointerStick: True` inside `stage_state["host"]` on **1–2 key teaching cues only** (typically `visual_proof` and/or `calc`, with explicit `pointTarget: [x, y]`). NEVER enable `pointerStick` on `hook`, `question`, `pause_cta`, `verdict`, or `outro`.
- **On-the-Run Reveals & Zero-Overlap Rule:** Never display the question headline or decision buttons (`binary_decision` / `choice_pills`) before the narrator actually asks them — wire `setupBeat`/`questionBeat` on `finance_hook` and `optionsBeat`/`promptBeat` (or `revealBeats`) on `binary_decision`/`choice_pills` so they pop in on the run. Never render a formula result, alpha pill, red stamp, or final verdict before the exact spoken beat. Never allow SVG chart labels to overlap (`curve_chart`, `glow_line_chart`, `sml_chart`, and `scatter_regression` automatically resolve vertical label collisions, and `audit_frame_geometry` enforces zero `svg_text_overlap` and `svg_text_clip`).
- **Valid `SFX_KINDS`:** `"pop"`, `"whoosh"`, `"tick"`, `"chime"`, `"thud"`, `"click"`, `"stamp"`, `"draw"`, `"riser"`.

---

## 2. Six Finance Visual Archetypes & Composable Primitives

Do NOT default to 2-stock line charts when another archetype fits better. Rotate across all 6 archetypes:

| # | Archetype | `archetype` Key | Primary Visual Primitives | Example Interview Topics | Animated Outro Shock |
|---|---|---|---|---|---|
| 1 | **Risk-Adjusted Return / Asset Pick** | `risk_return` | `glow_line_chart`, `sml_chart`, `bar_breakdown`, `binary_decision` | CAPM & Jensen's Alpha, Sortino vs Sharpe, Volatility Drag | Risk-free rate jumps `4% -> 6%`, shifting SML live |
| 2 | **Derivatives & Arbitrage Pricing** | `derivatives_arb` | `price_cards`, `payoff_chart`, `formula_pills`, `compact_table` | Put-Call Parity, Spot-Forward Arbitrage, Protective Put, Greeks | Animated `"Your turn"` 3-card `?` quiz (`stock $105`, `call $8`, `put ?`) |
| 3 | **Valuation, EV & DCF** | `valuation_ev` | `waterfall_bridge`, `formula_pills`, `choice_pills` | Enterprise Value vs Equity Value (why subtract cash), EV/EBITDA vs P/E leverage trap, WACC | Company raises `$200M` debt & holds cash; native bar morph (`toValue`/`morphBeat`) and ask EV change |
| 4 | **Fixed Income & Macro** | `fixed_income` | `curve_chart`, `formula_pills`, `binary_decision` | Bond Price-Yield Convexity, Duration vs Maturity, Yield Curve Inversion | Yields spike `+200 bps` along curve (`shockPoint`/`shockP` anchored to `beat`); ask which bond drops more |
| 5 | **3-Statement Accounting & CorpFin** | `accounting_corpfin` | `capital_stack`, `waterfall_bridge`, `compact_table` | `$10` Depreciation hits IS -> CFS -> BS, Profitable-but-Bankrupt Working Capital, Buyback vs Dividend | Tax rate flips `20% -> 40%`; Net Income & Cash bars morph live (`toValue`/`toDisplay`/`morphBeat`/`deltaTag`) |
| 6 | **Statistical / Factor Finance** | `factor_stats` | `scatter_regression`, `formula_pills`, `compact_table` | Beta Estimation & Outlier Trap, Correlation vs Covariance | Outlier point shifts; ask direction of Beta |

### Primitive Reference (`stage_state["blocks"]`)

Any numeric prop supports deterministic keyframe animation via `{"from": a, "to": b, "beat": "<keyword_key>", "start": 0.0, "dur": 0.65}` (optional `"linear": True`, `"round": True`).

- **Editorial Headers & Lower-Right Panels:**
  - `finance_hook`: `kicker`, `setupLine`, `questionLine`, `setupBeat`, `questionBeat`, `x=60`, `y=192`, `width=960`.
  - `concept_header`: `prefix`, `keyword`, `subtitle`, `x=60`, `y=200`, `width=960`.
  - `binary_decision`: `leftLabel`, `rightLabel`, `leftTone` (`"good"`/`"warn"`), `rightTone`, `optionsBeat` (or `revealBeats` for on-the-run button pop-in), `inPause`, `pauseProgress`, `pauseText`, `pauseSeconds`, `failedSide` (`"left"`/`"right"`), `stampText` (`"FAILED"`), `stampP` (or `stampBeat`/`stampAt`), `winnerSide`, `x=400`, `y=970`, `width=610`.
  - `choice_pills`: `prompt`, `promptBeat`, `options` (3–4 short strings), `optionsBeat` (or `revealBeats`), `inPause`, `pauseProgress`, `pauseText`, `pauseSeconds`, `correctIndex`, `showAnswer` (or `revealBeat`/`revealAt`), `x=405`, `y=970`, `width=605`.
  - `host_callout`: `lines` (`[{"text": "{gold:...}", "size": 34, "dim": False}]`), `formulaBox`, `badge`, `revealBeats`, `x=405`, `y=965`, `width=605`.
  - `compact_table`: `columns`, `rows`, `revealBeats`, `x=405`, `y=960`, `width=605`.
- **Finance Visuals (Center Stage `x=64`, `y=415..430`, `width=952`, `height=470..490`):**
  - `glow_line_chart`: `title`, `series`, `baseline`, `yLabels`, `calloutBox`, `drawP` (or `drawBeat`/`animateDraw`), `revealBeats`/`seriesBeats` (`-> seriesDrawPs`).
  - `sml_chart`: `rf`, `marketBeta`, `marketReturn`, `stockBeta`, `stockReturn`, `requiredReturn`, `alphaLabel`, `drawP`, `revealAlphaP` (or `alphaBeat`).
  - `bar_breakdown`: `bars` (supports per-bar `toValue`, `toDisplay`, `morphBeat`, `morphDur`), `revealBeats`, `dimPositiveP` (or `dimBeat`), `highlightIdx`, `stampText`, `stampP`.
  - `waterfall_bridge`: `title`, `steps` (supports per-step `toValue`, `toDisplay`, `morphBeat`, `morphDur`, `deltaTag`), `revealBeats`, `y=420`, `height=490` (**ban `shockStep` for all new episodes**).
  - `curve_chart`: `title`, `curves`, `xLabel`, `yLabel`, `shockPoint`, `shockP` (`0..1`, anchored to `beat`), `drawP`, `y=420`, `height=490`.
  - `capital_stack`: `title`, `columns` (per-item `revealBeat`, `morphBeat`, `morphDur`, `toValue`, `toTone`), `arrows`, `revealBeats`, `activeColBeats`, `y=420`, `height=490`.
  - `price_cards`: `cards` (3 color-bordered cards; per-card `toValue`, `toMystery`, `morphBeat`, `morphDur`), `revealBeats`, `subtitle`, `quizPrompt`, `y=430`.
  - `payoff_chart`: `title`, `mode` (`"split"`/`"merged"`), `strike`, `callLabel`, `putLabel`, `mergedLabel`, `mergeP` (`0..1`), `showConfetti`, `confettiP`, `drawP`, `y=420`, `height=490`.
  - `scatter_regression`: `points`, `trapSlope`, `trueSlope`, `trapLabel`, `trueLabel`, `drawP`.
  - `formula_pills`: `formulaHtml`, `rows`, `revealBeats` + `initialRevealCount`, `y=415`.

---

## 3. High-Stakes Firm-Challenge Hook Bank (`< 4s`)

Rotate firms across episodes (never repeat the same firm back-to-back):
`Goldman Sachs`, `Morgan Stanley`, `J.P. Morgan`, `Blackstone`, `BlackRock`, `Evercore`, `Lazard`, `Bridgewater`.

Use one of these crisp `< 4s` hook templates in `hook` (`style="hook"`):
- **PREFERRED / DEFAULT (~70–80% of episodes):** `"{Firm} says that if you can solve this {problem}, you can work with us."`
- **Occasional variant (~20–30% of episodes):** `"{Firm} says that if you can't solve this {problem}, you don't have a place with us."`

---

## 4. Mandatory 7-Beat Storyline (`61–75s`, `155–185` words)

1. **`hook` (`0–7s`, `style="hook"`):** Firm-challenge hook + `finance_hook` header + Frame-0 archetype visual animating live (no spoilers).
2. **`question` (`7–14s`, `style="explain"`, `pause_after >= 1.00`, `inPause=False`):** State the crisp decision or numerical target.
3. **`pause_cta` (`14–18s`, `style="explain"`, `pause_after = 2.50..2.60`, `inPause=True`):** Short pause prompt + `48px` centered radial countdown ring + alternating option-box shake (`binary_decision` or `choice_pills`) with `tick` SFX anchored at `speech_end`.
4. **`trap` (`18–26s`, `style="twist"`):** Debunk the intuitive wrong answer with tilted red `FAILED` stamp (`stamp` SFX).
5. **`concept` (`26–36s`, `style="explain"`):** `concept_header` + `formula_pills` revealing variables row-by-row synced to `keywords` / `revealBeats`.
6. **`visual_proof` + `calc` (`36–54s`, `style="explain"`):** Archetype proof visual (`waterfall_bridge`, `sml_chart`, `curve_chart`, `payoff_chart`, `bar_breakdown`, `scatter_regression`, `capital_stack`) + lower-right `compact_table` or `host_callout`. Enable `pointerStick: True` on **1–2 cues only**.
7. **`verdict` (`54–61s`, `style="twist"`, `pause_after >= 0.85`):** Final decision (`chime` SFX) + crisp takeaway sentence.
8. **`outro` (`61–70s`, `style="outro"` -> speed `1.05`):** **Mandatory Animated Parameter-Shock Bonus Question** (see Section 7).

---

## 5. Strict TTS Punctuation, Pause Engineering & Zero-Dash Rules (Enforced by `verify_script_punctuation`)

Every `CueSpec.text` is checked automatically by `interview_videos.v4.verify.verify_script_punctuation`. Follow these exact Kokoro-82M TTS rules on every cue so narration sounds crisp, deliberate, and studio-paced:

- **How Kokoro-82M Reads Punctuation:**
  - Periods (`.`) and question marks (`?`) produce crisp **`350–550ms`** breaths.
  - Commas (`,`) and colons (`:`) produce light **`~100–200ms`** micro-beats.
  - Long run-on sentences compress internal pauses into breathless, rushed speech.
  - **Writing Rule:** Keep every spoken clause short and punchy (**`8–13` words max** without `,`, `.`, `:`, `;`, `?`, `!`), place explicit `.`, `?`, `,`, or `:` at every natural rhetorical turn, and **NEVER** run a question straight into `"Pause and answer"` without a full `pause_after >= 1.00s`.
- **Mandatory Pause Cadence Table:**

| Cue / Transition | Required Setting | Hard Gate / Notes |
|---|---|---|
| `question` | `pause_after >= 1.00s` | Hard gate `>= 0.90s`; lets the question land before `"Pause and answer"` |
| `pause_cta` | `pause_after = 2.50–2.60s` | Drives the `48px` radial countdown ring + `tick` SFX at `speech_end` |
| Pre-`verdict` / pre-`outro` | `pause_after >= 0.85s` | Hard gate `>= 0.75s` before `outro`; gives the final takeaway room to breathe |
| `outro` | `style="outro"` (speed `1.05`) | Locked to speed `1.05` in `voice.py` so the closing parameter-shock challenge is never rushed |

- **Zero-Tolerance Dash Ban:**
  - **NEVER** use `-`, `--`, `—`, or `–` anywhere in spoken `CueSpec.text` — including em-dashes (`—`), en-dashes (`–`), double-hyphens (`--`), spaced hyphens (` - `), leading/trailing hyphens (`- `, ` -`), numeric hyphens, or ranges (`20-40%`, `10-20` — write `"twenty to forty percent"`, `"ten to twenty"`).
  - The **ONLY** permitted hyphen is a single `-` strictly inside an alphabetic compound word (`(?<=[A-Za-z])-(?=[A-Za-z])`, e.g., `trade-off`, `risk-free`, `put-call`, `three-statement`).
- **TTS Phonetic Clarity (Anti-Slur Rules):**
  - Avoid consonant/sibilant collisions across word boundaries that Kokoro-82M can slur into different words (e.g., avoid `"stocks skew"` -> write `"returns are skewed"`, avoid `"force scans"` -> write `"method checks"`).
  - Spell out math, ratios, and acronyms phonetically in `CueSpec.text` (e.g., `"cash flow from operations"` instead of raw `"CFO"`, `"earnings before interest and taxes"` or `"operating profit"` instead of rushed `"EBIT"` when unclear, `"percent"` instead of `"%"`).
  - Mentally read every spoken cue aloud to verify zero homophone ambiguity or rushed phrasing before finalizing.

---

## 6. Speech-Synced Animation Contract (`v4.4`)

Every visual reveal in a Finance episode MUST be driven by spoken `cue.keywords` — **NEVER** raw `start`/`dur` wall-clock timers (`revealCount: {"from": 1, "to": 4, "start": ..., "dur": ...}` is banned for new episodes).

- **Zero Ghost Bars (`revealBeats` → `itemRevealPs`):**
  - `directors.js` resolves `revealBeats` (and `seriesBeats`) into per-item `itemRevealPs` (`0..1`) with `initialRevealCount` off-by-one fixed.
  - Unrevealed items render at `opacity: 0` / `height: 0` / `visibility: hidden` — **zero dimmed ghost bars or ghost rows** before the speaker says them.
  - Pass `None` (`null` in JSON) in `revealBeats` for items already visible from an earlier cue (e.g., `[None, None, None, "add_back", "cash_up"]`), and omit trailing entries to keep later items hidden until a subsequent cue.
- **Spoiler-Free Frame 0 (`hook`):**
  - Frame 0 MUST show the firm hook header + clean axis-ready/mystery frame WITHOUT spoiling input numbers (`$10`, `20%`) or answers (`-$8`, `+$2`) before they are spoken.
  - Use `setupBeat` and `questionBeat` on `finance_hook` (`setupRevealP` / `questionRevealP`) so the setup line and question headline land on exact spoken beats.
- **Primitive-Specific Beat Wiring:**
  - `capital_stack`: drive column reveals with `revealBeats`, active column spotlight with `activeColBeats`, and per-line-item reveals with `revealBeat` inside `columns[i].items`.
  - `glow_line_chart`: drive per-series stroke-draw with `revealBeats` or `seriesBeats` (`directors.js` injects `seriesDrawPs`).
  - `waterfall_bridge`, `bar_breakdown`, `compact_table`, `formula_pills`, `price_cards`, `host_callout`: drive every bar, row, card, or callout line via `revealBeats`.
- **Unambiguous Multi-Word Needles:**
  - Every `cue.keywords` value MUST be an unambiguous needle of length `>= 4` (prefer 2–3 word phrases like `"save two dollars"`, `"forty percent"`, `"Income Statement"` whenever words repeat — never 1–3 char substrings).
- **Mandatory Verification Gate (`verify_speech_sync`):**
  - Every episode MUST pass `verify_speech_sync(episode)` with `0` errors: every beat key referenced anywhere in `stage_state.blocks` MUST exist in `cue.keywords`, and every keyword needle MUST match `cue.text`.

---

## 7. Native Live Outro Morphing Contract (`v4.4`)

Every episode MUST end with a **concrete, solvable, comment-worthy bonus question** paired with a **native live visual morph** triggered on the spoken shock beat — NEVER a static screen, NEVER a generic `"Follow for more"` alone, and **NEVER a floating `shockStep` popup** (`shockStep` is banned for all new episodes).

| Primitive | Native Live Outro Morph Recipe |
|---|---|
| `waterfall_bridge` | Set `toValue`, `toDisplay`, `morphBeat`, `morphDur` (`0.75–0.90`), and `deltaTag` directly on the changing step(s). The Y-axis stays locked across initial + target union, bars stretch smoothly live, and downstream bars float automatically with the new baseline. **Never use `shockStep`.** |
| `bar_breakdown` | Set `toValue`, `toDisplay`, `morphBeat`, `morphDur` on the shocked bar(s) so heights and labels morph live on the spoken beat. |
| `glow_line_chart` | Reveal a new shocked scenario curve on beat via `revealBeats` / `seriesBeats` → `seriesDrawPs` (or on `sml_chart`, animate `rf` / `stockReturn` via `{"from": 4, "to": 6, "beat": "<key>", "dur": 0.85}`). |
| `capital_stack` | Set `toValue`, `toTone`, `morphBeat`, `morphDur` on individual line items inside `columns[i].items`, paired with `activeColBeats` highlighting the impacted statement. |
| `price_cards` | Set `toValue`, `toMystery: True`, `morphBeat`, `morphDur` on cards so they execute a 3D horizontal flip (`scaleX`) into a `"?"` comment quiz. |
| `compact_table` | Use `revealBeats` → `itemRevealPs` to pop in the updated outro scenario rows in lockstep with a morphing center-stage chart. |

Invite viewers explicitly to drop their answer in the comments.

---

## 8. Step-by-Step Production Workflow

1. **Idea & Deduplication:**
   - Load `scripts/engine/interview_videos/v4/idea_log.json` via `load_log`.
   - Pick an unused Finance archetype & topic and compute `fp = fingerprint_episode("finance", archetype, topic_key)` from `interview_videos.v4.idea_log`. Confirm `not already_used(log, fp)`.
2. **Author Episode Module & Independent Oracle:**
   - Create `scripts/engine/interview_videos/v4/episodes/<slug>.py` defining `EPISODE = EpisodeSpec(slug=..., track="finance", has_host=True, host_persona="pivot_finance", ...)` (or `host_persona="finance"` ONLY if the user explicitly asked for a video with a face) and a pluggable **`verify_payload(payload: dict) -> dict`** function that independently proves every financial number, equation, sign, and decision in `EPISODE.payload` (returning `{"answer": ..., ...}`).
   - Register `<slug>` in `scripts/engine/interview_videos/v4/episodes/__init__.py` (`EPISODES`).
   - Record the fingerprint with `append_idea(Path("scripts/engine/interview_videos/v4/idea_log.json"), "finance", slug, fp, source)`.
3. **Verify Math, Punctuation, Speech-Sync & Tests (Hard Gate):**
   ```powershell
   python -m pytest interview_videos/v4/tests/ -q
   python -m interview_videos.v4.cli verify <slug>
   ```
   Confirm `verify_payload`, `verify_script_punctuation`, and `verify_speech_sync` all pass with `0` errors before rendering.
4. **Geometry & Visual Frame Audit (Hard Gate):**
   - Confirm no other `interview_videos.v4.cli render` or `audit-frames` process is running.
   - Run:
     ```powershell
     python -m interview_videos.v4.cli audit-frames <slug> --safe-zones
     ```
   - Run `audit_frame_geometry` from `interview_videos.v4.renderer` against the generated `manifest.json` and confirm `violations == []` (`0` safe-zone or overlap errors). Visually inspect `scripts/engine/interview_videos/v4/output/<slug>/qa_sheet.jpg` and `cover.jpg`.
5. **Render 60fps 1080×1920 Master:**
   ```powershell
   python -m interview_videos.v4.cli render <slug> --fps 60 --workers 3
   ```
   Confirm probed duration is `61.0–75.0s` (`1080×1920`, `60.0fps`, `yuv420p`). If outside `61–75s`, adjust cues/pauses within the rules above and re-render.
6. **Write Companion Social Copy & Stop for Review:**
   - Beside `scripts/engine/interview_videos/v4/output/<slug>/demo.mp4`, write:
     - `caption.txt`: concise TikTok caption with hook + comment CTA + 4–6 relevant hashtags.
     - `youtube.txt`: line 1 = Shorts title (`<= 70` chars), blank line, then description with takeaway, bonus question CTA, and hashtags.
   - Show the user the local path to `demo.mp4` (and `qa_sheet.jpg` if helpful). **STOP and wait for explicit user review.**
7. **Selective Revision Loop:**
   - Apply feedback ONLY to the slugs the user names.
   - Re-render ONLY when visuals or spoken narration change; caption/title edits rewrite `caption.txt` / `youtube.txt` without re-rendering.
   - Show revised videos again and repeat until explicit approval (`"approved"`, `"looks good"`, `"ship it"`).
8. **Optional Google Drive Delivery (Only After Explicit Approval):**
   - Ask for the Drive destination folder if not already provided.
   - Upload ONLY `demo.mp4`, `cover.jpg`, `qa_sheet.jpg`, `storyboard.md`, `caption.txt`, and `youtube.txt` (never upload `.wav`, tokens, or fonts).
   - Prefer a connected Drive upload tool if available; otherwise use an already configured `rclone` remote (`rclone listremotes`; resolve a bare folder name via `rclone lsjson <remote>: --dirs-only --recursive` and require one exact match; never create a folder without user agreement):
     ```text
     rclone copy "<staging>" "<remote>:<confirmed/folder>" --immutable --checksum
     rclone check "<staging>" "<remote>:<confirmed/folder>" --one-way
     ```
   - Leave local files in place and report the destination and file count.
