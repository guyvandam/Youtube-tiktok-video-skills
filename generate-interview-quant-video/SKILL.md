---
name: generate-interview-quant-video
description: >-
  Invents, verifies, renders, revises, and optionally uploads original
  60fps Quant interview Shorts (61-75s, 1080x1920, -16 LUFS) across 9
  probability, invariant, Markov, 3D combinatorics, Monte Carlo simulation,
  and first-step recursion archetypes using the interview_videos/v4 engine.
  Use when the user asks for a quant interview video, names
  generate-interview-quant-video, or asks for N quant videos.
disable-model-invocation: true
---

# Generate an Interview Quant Video (`v4`)

This skill is **100% self-contained**: its bundled engine lives at `scripts/engine/interview_videos/v4/` inside this skill folder. Read [setup & rendering](references/rendering.md) (install `scripts/requirements.txt` + Playwright Chromium, `ffmpeg`/`ffprobe` on `PATH`, and pass `--provider edge` if Kokoro-82M is not installed locally) and [Drive delivery](references/drive.md). Run all `python -m ...` commands from `scripts/engine`.

Count defaults to `1`. If the user specifies `N`, generate `N` distinct Quant episodes, one slug at a time. Never edit existing flagship demos unless the user explicitly asks to revise them.

---

## 1. Output & Technical Contract

- **Video:** `1080×1920` (9:16), `60.0 fps`, `yuv420p` (`bt709`), H.264 + AAC, duration **`61.0–75.0s`** (`155–185` spoken words).
- **Audio:** `-16.0 LUFS` integrated, true peak `<= -1.0 dBFS`, Kokoro-82M (`0.6*am_michael+0.4*am_puck`, provider `kokoro`) or Edge-TTS fallback.
- **Stage & Safe Zones:** Cool midnight editorial backdrop with animated host (`has_host=True`, `floorY = 1480`). Every visible `[data-box]` MUST satisfy `x >= 44`, `x + w <= 1036`, `y >= 170`, `y + h <= 1520` with **`0` pairwise overlaps**, **`0` `svg_text_overlap`**, and **`0` `svg_text_clip`** (verified by `audit_frame_geometry`).
- **Host Face Option (Default: Without Face):**
  - **Without face (DEFAULT — Pivot-man):** Set `host_persona="pivot_quant"` whenever the user asks for `"without face"` / `"faceless"` / `"pivot"`, or does not specify a face preference.
  - **With face (OPT-IN — Expressive Illustrated Host):** Set `host_persona="quant"` ONLY when the user explicitly requests `"with face"` / `"expressive face"` / `"illustrated face"`.
- **Host Positioning:** Default `host: { x: 215, scale: 1.0, facing: 1 }` on lower-left so right-side panels (`x=405..415`, `width=590..605`, `y=965..1035`) sit cleanly beside the host without overlapping.
- **Selective Pointer Stick:** Enable matte-gold `pointerStick: True` inside `stage_state["host"]` on **1–2 key teaching cues only** (typically `key_insight` / `invariant` / `complement` / `fractions`, with explicit `pointTarget: [x, y]`). NEVER enable `pointerStick` on `hook`, `question`, `pause_cta`, `answer`/`reveal`, or `outro`.
- **On-the-Run Reveals & No-Spoiler Rule:** Never display the question subtitle, prompt, or answer options (`choice_pills` / `binary_decision`) before the narrator actually asks them! Wire `subtitleBeat` on `quant_header` and `promptBeat`/`optionsBeat` (or `revealBeats`) on `choice_pills` so elements animate in on the run as spoken. Never plot hidden card values, light final perfect-square cells, show match glow before the trial, or reveal complement fractions/posterior probabilities before they are spoken. Keep card/coin flips symmetric and beat-synced.
- **Proportional Visual Fill & Concrete Playable Examples:** Never leave large empty dead space inside a visual window when only a few objects are shown (`renderTurnSequence` auto-scales to `76..136px` hero coins with embossed rings and `HEADS`/`TAILS` micro-sublabels whenever `rows=[]`). For game/rule puzzles (especially coin-flip, dice, and card games), show 1–2 concrete playable examples (`"You flip heads, you win"`, `"You flip tails, I flip heads, I win"`) with visible `HEADS`/`TAILS` coin faces, dimmed `"—"` unplayed slots, `"WIN!"` winner halos, and an animated `outcomeBanner`.
- **Valid `SFX_KINDS`:** `"pop"`, `"whoosh"`, `"tick"`, `"chime"`, `"thud"`, `"click"`, `"stamp"`, `"draw"`, `"riser"`.

---

## 2. Nine Quant Visual Archetypes & Composable Primitives

Rotate across all 9 archetypes instead of repeating a single puzzle template:

| # | Archetype | `archetype` Key | Primary Visual Primitives | Example Interview Puzzles | Animated Outro Twist |
|---|---|---|---|---|---|
| 1 | **Threshold / Optimal Stopping** | `optimal_stopping` | `card_pair`, `number_line`, `comparison_bars` | Two Hidden Cards (Cover's Theorem), Secretary Problem, Dice Reroll EV | `number_line` animates `infinityStretchP: 0 -> 1` (`0..100` to `-∞..+∞`); ask if trick still beats 50% |
| 2 | **Grid / Parity / Invariants** | `grid_invariant` | `grid_toggle` (with SVG micro-grid zoom-out) | 100 Lightbulbs, Prime Grid, Checkerboard Dominoes, 100 Airplane Seats | `grid_toggle` animates `zoomOutP: 0 -> 1` (`10×10 -> 25×40`, `1,000` bulbs) with pulsing `?` |
| 3 | **Bayes & Conditional Probability** | `bayes_conditional` | `card_fan`, `slot_matrix`, `comparison_bars` | Biased 3-Card Dealer, Monty Hall, Defective Coin / Medical Test | Bias shifts `75% -> 90%`; ask new posterior |
| 4 | **Expected Value & Markov Chains** | `ev_markov` | `prob_tree`, `comparison_bars` | Expected Flips for `HH` vs `HT`, Gambler's Ruin, Dice Stopping Game | Target pattern mutates `HH -> HTH`; ask which is faster |
| 5 | **3D Combinatorics & Geometry** | `combinatorics_3d` | `isometric_cube`, `slot_matrix` | 3×3×3 Painted Cube (27 pieces), Broken Stick Triangle, Random Chord | `isometric_cube` animates `scaleToN` / `scaleP` (`3×3×3 -> 10×10×10`) or `explodeP`; ask unpainted core count |
| 6 | **Binomial / Coin-Flip Bet & Distribution** | `binomial_coins` | `coin_grid`, `distribution_bars`, `comparison_bars` | 10 Flips Exactly 5 Heads vs. Not 5, 100-Flip Fair Coin Parity, Biased Coin Majority | Shift flip count or coin bias (`50% -> 60%` on `coin_grid` `biasLabel`); ask new mode/probability |
| 7 | **Shuffled Deck & Monte Carlo Bankroll / Ruin** | `deck_ruin` | `deck_grid`, `bankroll_paths`, `comparison_bars` | Adjacent Same-Rank Pair in 52 Cards, Gambler's Ruin (\$10 to \$0), Kelly Sizing Blowup | Scale starting bankroll or deck size; ask new ruin or match probability |
| 8 | **Dice Complement / Birthday Paradox** | `dice_complement` | `dice_row`, `comparison_bars` | 4 Dice At Least Two Match (`13/18`), 23-Person Birthday Paradox, 6-Die No-Repeats | `dice_row` animates `morphToCount: 3` via `morphBeat` (`4 dice -> 3 dice`); ask if edge flips to house |
| 9 | **Turn-Based First-Step Analysis / Recursion** | `first_step_recursion` | `turn_sequence`, `prob_tree` | First-to-Heads Alternating Coin (`2/3`), Three-Player Duel, Alternating Die-6 Race | `turn_sequence` animates `morphBiasPct: 60` via `morphBeat` (`50% -> 60% Heads`); ask new first-mover win % |

### Primitive Reference (`stage_state["blocks"]`)

Any numeric prop supports deterministic keyframe animation via `{"from": a, "to": b, "beat": "<keyword_key>", "start": 0.0, "dur": 0.65}` (optional `"linear": True`, `"round": True`).

- **Editorial Headers & Lower-Right Panels:**
  - `quant_header`: `label` (`"Quant interview"`), `number` (`"#01"`), `subtitle`, `subtitleBeat` (on-the-run subtitle reveal), `x=60`, `y=196`, `width=960`.
  - `choice_pills`: `prompt`, `promptBeat`, `options` (2–4 short strings), `optionsBeat` (or `revealBeats` for per-option pop-in), `inPause`, `pauseProgress`, `pauseText`, `pauseSeconds`, `correctIndex`, `showAnswer` (or `revealBeat`/`revealAt`), `x=405..415`, `y=970..1035`, `width=590..605`.
  - `host_callout`: `lines` (`[{"text": "{gold:...}", "size": 34, "bold": True, "tone": "muted"}]`), `formulaBox`, `badge`, `revealBeats`, `x=405..415`, `y=965..1035`, `width=590..605`.
- **Core Quant Visuals (Center Stage `x=64`, `y=345..650`, `width=952`):**
  - `card_pair`: `cards`, `flipP` (or `flipBeat`/`flipAt`), `x=140`, `y=410`, `width=800`.
  - `number_line`: `min`, `max`, `mid`, `points`, `pointsRevealP`, `threshold` (or `thresholdFrom`/`thresholdTo`/`thresholdBeat`), `thresholdLabel`, `band`, `bands`, `infinityStretchP` (`0..1`), `x=64`, `y=650`, `width=952`, `height=240`.
  - `grid_toggle`: `rows`, `cols`, `litCells`, `highlightCells`, `label`, `zoomOutP` (`0..1`), `targetRows` (`25`), `targetCols` (`40`), `zoomBadge`, `x=64`, `y=420`, `width=952`, `height=460`.
  - `card_fan`: `cards`, `highlightIndex`, `biasLabel`, `x=64`, `y=420`, `width=952`.
  - `slot_matrix`: `rows`, `revealBeats` (`itemRevealPs`), `revealP`, `filterP`, `flipP`, `x=64`, `y=420`, `width=952`.
  - `prob_tree`: `title`, `nodes`, `edges`, `revealDepth` (or `depthBeats` + `initialDepth`), `highlightPath`, `x=64`, `y=380`, `width=952`, `height=490`.
  - `isometric_cube`: `size` (`3`), `paintedColor`, `coreColor`, `explodeP` (`0..1`), `highlightCategory` (`"all"`/`"corners"`/`"edges"`/`"centers"`/`"core"`), `prevHighlightCategory`, `highlightBeat` (`highlightP`), `scaleToN`, `scaleP` (`0..1`), `x=64`, `y=345..380`, `width=952`, `height=500..610`.
  - `comparison_bars`: `items` (`[{"label", "pct", "valueLabel", "tone"}]`), `revealBeats` (`itemRevealPs`), `revealDur`, `x=64`, `y=380..430`, `width=952`.
- **Extended Quant Visuals (Archetypes #6–#9, Center Stage `x=64`, `y=365..380`, `width=952`, `height=450..480`):**
  - `coin_grid`: `rows` (`2`), `cols` (`5`), `coins` (`["H"|"T"|"?" | {"side", "highlight", "flipP"}]`), `flipP` (or `flipBeat`/`flipAt`), `tossBeat`/`tossP`, `trials` (multi-trial sequence with `initialScoreboard`), `scoreboard` (`{"leftName", "leftScore", "rightName", "rightScore"}`), `simSummary`, `biasLabel`, `x=64`, `y=380`, `width=952`, `height=480`.
  - `distribution_bars`: `title`, `labels`, `values` (percentages or unit probs), `highlightIndices`, `modeIndex`, `callout`, `revealBeats` (`itemRevealPs`), `x=64`, `y=380`, `width=952`, `height=480`.
  - `deck_grid`: `cards` (up to 52 strings like `"A♠"`, `"10♥"` or `{"rank", "suit", "color"}`), `revealCount` (animatable `{from, to, beat, dur}`), `matchPairs` (`[[i, j], ...]`), `trials` (multi-trial deal/settle sequence), `scoreboard`, `scoreLabel`, `x=64`, `y=380`, `width=952`, `height=480`.
  - `bankroll_paths`: `title`, `paths` (`[[10, 11, ...] | {"values": [...], "ruined": bool}]`), `startVal` (`10`), `ruinVal` (`0`), `drawP` (or `drawBeat`/`drawDur`), `ruinStat`, `x=64`, `y=380`, `width=952`, `height=480`.
  - `dice_row`: `dice` (`[1..6, ...]`), `fractions` (`["6/6", "5/6", ...]`), `revealBeats` (maps to `revealFractionsPs` — fractions stay hidden until spoken!), `matchIndices`, `matchGlowP`, `rollBeat`/`shakeBeat`/`rollP`, `trials` (multi-trial roll/shake + `initialScoreboard` + per-trial `scoreboard`), `scoreboard`, `morphToCount`, `morphBeat` (maps to `morphP`), `morphDur`, `x=64`, `y=365..380`, `width=952`, `height=450..460`.
  - `turn_sequence`: `slots` (`[{"turn": 1, "player": "ME", "state": "?"|"H"|"T"|"—", "winner": bool, "dim": bool, "arrow": bool}]`), `sequentialFlips` (`True` default — flips active non-dim coins sequentially across `[0, 0.72]`), `turnBeats` (per-slot coin flip/spin), `trials` (each trial may include `slots`, `scoreboard`, `outcomeBanner`, `turnBeats`), `outcomeBanner` (`{"text": "...", "tone": "good"|"warn"|"gold"}`), `rows` (when `rows=[]`, hero mode automatically scales coins up to `76..136px` with `HEADS`/`TAILS` sublabels and omits the empty rows container), `revealBeats` (maps to `rowRevealPs`), `biasPct` (`50`), `morphBiasPct` (`60`), `morphBeat` (maps to `morphP`), `x=64`, `y=380`, `width=952`, `height=480`.

---

## 3. Speech-Synced Animation Contract (Enforced by `verify_speech_sync`)

Every animated visual reveal or morph MUST fire on the exact spoken word via `cue.keywords` — never leave items pre-revealed or guess raw timestamps when a spoken anchor exists:

- **`revealBeats` (multi-item staggered reveal):**
  - On `comparison_bars`, `slot_matrix`, `distribution_bars` -> automatically resolves to per-item `itemRevealPs`.
  - On `dice_row` -> automatically resolves to `revealFractionsPs` (each under-die fraction stays hidden until its spoken beat).
  - On `turn_sequence` -> automatically resolves to `rowRevealPs` (each recursive case slides in on its spoken beat).
- **`morphBeat` -> `morphP`:** Drives smooth state morphs (`dice_row` `morphToCount: 3`, `turn_sequence` `morphBiasPct: 60`) synced to the spoken outro twist.
- **`depthBeats` -> fractional `revealDepth`:** Drives level-by-level expansion on `prob_tree` synced to spoken branches.
- **`highlightBeat` -> `highlightP`:** Drives smooth category crossfades on `isometric_cube` (pair with `prevHighlightCategory`).
- **Hard Gate (`verify_speech_sync(episode)`):**
  - Every beat key referenced in `stage_state["blocks"]` (`beat`, `revealBeats`, `morphBeat`, `depthBeats`, `highlightBeat`, `drawBeat`, `flipBeat`, `thresholdBeat`, etc.) MUST exist in that cue's `keywords` dict.
  - Every needle in `cue.keywords` MUST match `cue.text` (use length `>= 4`, and use a multi-word phrase like `"five sixths"` or `"twenty-eight percent"` whenever a single word repeats in the cue).

---

## 4. Physical Motion & Multi-Trial State Sync Contract

Whenever a Quant episode narrates live rolls, coin flips, card deals, or turn-by-turn trials, it MUST obey these four rules:

1. **Zero Premature Score/Outcome Spoilers:** Never show a final trial score (e.g., `Host 0 — 2 You`) or post-roll gold match highlight before that trial finishes landing on screen. Always initialize `initialScoreboard` at `0 — 0` (neutral state) before Trial 0's spoken `beat`.
2. **1-to-1 Narration-to-Visual Parity via `trials`:** Whenever narration walks through multiple live trials (e.g., *"Roll one: pair of fours... Roll two: pair of twos..."*), declare a `trials` array on `dice_row`, `coin_grid`, `deck_grid`, or `turn_sequence`. Each trial entry MUST specify its spoken `beat` (registered in `cue.keywords`), its exact landed outcome (`dice`/`coins`/`cards`/`slots`), its `matchIndices`/`matchPairs`, and its updated `scoreboard`. Never leave static dice/coins frozen while narrating a new roll or flip.
3. **Mandatory Physical Action Motion for Stochastic Primitives (Deterministic, Zero `Math.random()`):**
   - `dice_row`: damped horizontal shake + parabolic bounce + tumble rotation + deterministic pip cycling (`0 < actionP < 0.72`), snapping cleanly onto landed faces at `0.72`; pair each trial's `beat` with `"click"` / `"pop"` / `"thud"` impact SFX.
   - `coin_grid`: parabolic vertical toss arc + multi-half-turn spin with mid-air H/T alternation (`tossP` / `flipP`).
   - `deck_grid`: smooth deal/slide settle motion synced to `trials` and `scoreLabel` / `scoreboard`.
   - `turn_sequence`: `turnBeats` coin flip/spin on top `slots` coins + `trials` support.
4. **Post-Landing Highlight & Score Pop:** During active motion (`0 < actionP < 0.72`), `matchGlowP` resets to `0` (preventing Trial `k-1`'s glow from bleeding into Trial `k`) and the scoreboard holds `prevScoreboard`. Only after landing (`actionP >= 0.72`) does `matchGlowP` ramp `0 -> 1`; at `actionP >= 0.78`, the winning side's score increments with a crisp `1.0 -> 1.24 -> 1.0` scale-pop. Sync lower-right `host_callout` lines via `revealBeats` so on-screen text tracks each trial 1-to-1.

---

## 5. High-Stakes Firm-Challenge Hook Bank (`< 4s`)

Rotate firms across episodes (never repeat `"Jane Street loves this puzzle."` back-to-back):
`Jane Street`, `Citadel`, `Two Sigma`, `Hudson River Trading`, `Optiver`, `D. E. Shaw`, `SIG`, `Jump Trading`, `IMC Trading`.

Use one of these crisp `< 4s` hook templates in `hook` (`style="hook"`):
- **PREFERRED / DEFAULT (~70–80% of episodes):**
  - `"{Firm} says that if you can solve this {problem}, you can work with us."`
  - `"{Firm} says if you can solve this {bet/puzzle}, you belong on the trading floor."`
- **Occasional variant (~20–30% of episodes):**
  - `"{Firm} says that if you can't solve this {problem}, you don't have a place with us."`
  - `"{Firm} says if you get this {bet/puzzle} wrong, you're not ready for the trading floor."`

---

## 6. Two Proven Quant Storytelling Structures (`61–75s`, `155–185` words)

Choose the structure that best fits the archetype:

### Structure A: Concrete Example → Invariant Proof
*Best for `optimal_stopping`, `grid_invariant`, `bayes_conditional`, `ev_markov`, `combinatorics_3d`, `first_step_recursion`.*
1. **`hook` (`0–7s`, `style="hook"`):** Rotated quant-firm challenge hook + `quant_header` (`Quant interview #NN`) + Frame-0 concrete setup visual (zero spoilers).
2. **`question` (`7–14s`, `pause_after >= 1.00`, `inPause=False`) + `pause_cta` (`14–18s`, `pause_after = 2.50..2.60`, `inPause=True`):** Crisp puzzle question -> dramatic breath -> `48px` centered radial countdown ring + alternating option-box shake (`choice_pills`) with `tick` SFX at `speech_end`.
3. **`naive_trap` / `concrete_example` (`18–30s`, `style="twist"`):** Test a concrete small number (`37` & `71`, bulb `#12`, `3×3×3`) visually so the viewer feels why naive intuition fails.
4. **`key_insight` / `invariant` (`30–48s`, `style="explain"`):** Reveal the mathematical symmetry, pairing, threshold, or first-step recursion with matte-gold `pointerStick: True` on **1–2 teaching cues only** + lower-right `host_callout`.
5. **`proof` + `answer` (`48–60s`, `style="twist"`, `pause_after >= 0.85`):** General rule (`floor(sqrt(N))`, `P(win) > 50%`, exact posterior/EV) + `choice_pills` (`showAnswer=True`, `chime` SFX).
6. **`outro` (`60–70s`, `style="outro"` -> speed `1.05`):** Mandatory Animated Scale/Domain Twist Bonus Question.

### Structure B: Live Trial Simulation → 1,000-Game Monte Carlo → Analytic Proof → Animated Outro
*Best for `dice_complement`, `binomial_coins`, `deck_ruin` (betting & simulation puzzles).*
1. **`hook` (`0–7s`, `style="hook"`):** Firm-challenge hook + clean setup visual (`dice_row`, `coin_grid`, or `deck_grid` — zero spoilers).
2. **`question` (`pause_after >= 1.00`, `inPause=False`) + `pause_cta` (`pause_after = 2.50..2.60`):** State the even-money bet (`"Take the bet"` vs `"Pass"`) with countdown ring + alternating option-box shake.
3. **`trial` (`style="twist"`):** Run 1–2 live trial outcomes using `trials` + `initialScoreboard` (`0 — 0`), triggering deterministic physical roll/toss/deal motion on each trial's spoken `beat` (paired with `"click"`/`"pop"` SFX), post-landing gold match highlights (`matchGlowP`), step-synced scoreboard pop (`0—0 -> 0—1 -> 0—2`), and `revealBeats`-synced `host_callout` lines so the viewer immediately feels the edge without spoilers.
4. **`sim` (`style="explain"`):** Run a `1,000`-game Monte Carlo simulation on `comparison_bars`, `distribution_bars`, or `bankroll_paths`, revealing empirical percentages via `revealBeats` / `drawBeat`.
5. **`complement` / `proof` + `reveal` (`pause_after >= 0.85`):** Flip to the analytic proof (e.g. `6/6 × 5/6 × 4/6 × 3/6` via `revealBeats` on `dice_row`, with `pointerStick: True` on 1–2 teaching cues), then lock the exact answer + `choice_pills` (`showAnswer=True`).
6. **`outro` (`style="outro"` -> speed `1.05`):** Animated parameter morph (`morphToCount: 3`, `morphBiasPct: 60`, etc.) synced via `morphBeat` + comment CTA.

---

## 7. Strict TTS Punctuation, Pause Engineering & Zero-Dash Rules (Enforced by `verify_script_punctuation`)

Every `CueSpec.text` is checked automatically by `interview_videos.v4.verify.verify_script_punctuation`. Follow these exact Kokoro-82M TTS rules so every cue lands with crisp, deliberate pacing:

- **How Kokoro-82M Reads Punctuation:**
  - Periods (`.`) and question marks (`?`) produce crisp **`350–550ms`** breaths; commas (`,`) and colons (`:`) produce light **`~100–200ms`** micro-beats.
  - Long run-on sentences compress pauses into breathless speech. Keep every unpunctuated clause short and punchy (**`8–13` words max** without `,`, `.`, `:`, `;`, `?`, `!`), place explicit `.`, `?`, `,`, or `:` at every rhetorical turn, and **NEVER** run a question straight into `"Pause and answer"` without a full `pause_after >= 1.00s`.
- **Zero-Tolerance Dash Ban:**
  - **NEVER** use `-`, `--`, `—`, or `–` anywhere in spoken `CueSpec.text` — including em-dashes (`—`), en-dashes (`–`), double-hyphens (`--`), spaced hyphens (` - `), leading/trailing hyphens (`- `, ` -`), numeric hyphens, or ranges (`20-40%`, `1-100` — write `"twenty to forty percent"`, `"one to one hundred"`).
  - The **ONLY** permitted hyphen is a single `-` strictly inside an alphabetic compound word (`(?<=[A-Za-z])-(?=[A-Za-z])`, e.g., `trade-off`, `coin-flip`, `four-dice`, `hundred-bulb`, `twenty-eight`).
- **TTS Phonetic Clarity (Anti-Slur Rules):**
  - Avoid consonant/sibilant collisions across word boundaries that Kokoro-82M can slur into different words (e.g., avoid `"force scans"` -> write `"method checks"`, avoid `"six sixths"` back-to-back without clear rhythm -> `"six out of six"`).
  - Spell out math, fractions, and shorthand phonetically in `CueSpec.text` (`"expected value"` instead of rushed `"EV"`, `"percent"` instead of `"%"`, `"two-thirds"` instead of `"2/3"`).
  - Mentally read every spoken cue aloud for homophone ambiguity and crisp articulation before finalizing.
- **Mandatory Pause Cadence Table:**

| Cue / Transition | Required Setting | Hard Gate / Notes |
|---|---|---|
| `question` | `pause_after >= 1.00s` | Hard gate `>= 0.90s`; full beat before `"Pause and answer"` |
| `pause_cta` | `pause_after = 2.50–2.60s` | Drives radial countdown ring + `tick` SFX at `speech_end` |
| Cue before `outro` | `pause_after >= 0.85s` | Hard gate `>= 0.75s`; lets final proof/verdict settle before the outro twist |
| `outro` | `style="outro"` (speed `1.05`) | Locked to speed `1.05` in `voice.py` so the closing twist is unhurried |

---

## 8. Mandatory Animated Outro-Twist Contract

Every episode MUST end with a **concrete, solvable, comment-worthy scale/domain twist** paired with a **live visual state mutation** (NEVER a static screen):
- Examples: `grid_toggle` animating `zoomOutP: {"from": 0, "to": 1}` (`10×10 -> 25×40`, `1,000` bulbs); `number_line` animating `infinityStretchP: {"from": 0, "to": 1}` (`0..100 -> -∞..+∞`); `isometric_cube` animating `scaleToN=10, scaleP: {"from": 0, "to": 1}`; `dice_row` animating `morphToCount=3, morphBeat="three_dice"`; `turn_sequence` animating `morphBiasPct=60, morphBeat="sixty"`; `prob_tree` mutating target sequence (`HH -> HTH`).
- Invite viewers explicitly to comment their answer or percentage.

---

## 9. Step-by-Step Production Workflow

1. **Idea & Deduplication:**
   - Load `scripts/engine/interview_videos/v4/idea_log.json` via `load_log`.
   - Pick an unused Quant archetype & puzzle and compute `fp = fingerprint_episode("quant", archetype, topic_key)` from `interview_videos.v4.idea_log`. Confirm `not already_used(log, fp)`.
2. **Author Episode Module & Independent Oracle:**
   - Create `scripts/engine/interview_videos/v4/episodes/<slug>.py` defining `EPISODE = EpisodeSpec(slug=..., track="quant", has_host=True, host_persona="pivot_quant", ...)` (or `host_persona="quant"` ONLY if the user explicitly asked for a video with a face) and a pluggable **`verify_payload(payload: dict) -> dict`** function that proves the exact analytical result AND (for probability/EV puzzles) cross-checks it with a seeded Monte Carlo simulation (`>= 50,000` trials, `100,000` preferred within `±0.5%`), returning `{"answer": ..., ...}`.
   - Register `<slug>` in `scripts/engine/interview_videos/v4/episodes/__init__.py` (`EPISODES`).
   - Record the fingerprint with `append_idea(Path("scripts/engine/interview_videos/v4/idea_log.json"), "quant", slug, fp, source)`.
3. **Verify Math, Punctuation, Speech Sync & Tests (Hard Gate):**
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
   - Run `audit_frame_geometry` from `interview_videos.v4.renderer` against the generated `manifest.json` and confirm `violations == []`. Visually inspect `scripts/engine/interview_videos/v4/output/<slug>/qa_sheet.jpg` and `cover.jpg`.
5. **Render 60fps 1080×1920 Master:**
   ```powershell
   python -m interview_videos.v4.cli render <slug> --fps 60 --workers 3
   ```
   Confirm probed duration is `61.0–75.0s` (`1080×1920`, `60.0fps`, `yuv420p`). If outside `61–75s`, adjust cues/pauses within the rules above and re-render.
6. **Write Companion Social Copy & Stop for Review:**
   - Beside `scripts/engine/interview_videos/v4/output/<slug>/demo.mp4`, write:
     - `caption.txt`: concise TikTok caption with hook + comment CTA + 4–6 relevant hashtags.
     - `youtube.txt`: line 1 = Shorts title (`<= 70` chars), blank line, then description with intuition, bonus twist CTA, and hashtags.
   - Show the user the local path to `demo.mp4`. **STOP and wait for explicit user review.**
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
