---
name: generate-interview-leetcode-video
description: >-
  Invents, verifies, renders, revises, and optionally uploads original
  60fps LeetCode/DSA interview Shorts (61-75s, 1080x1920, -16 LUFS) on
  pure #000000 OLED canvas with the 7-beat escalating storyline using
  the interview_videos/v4 engine. Use when the user asks for a LeetCode
  or coding interview video, names generate-interview-leetcode-video, or
  asks for N LeetCode videos.
disable-model-invocation: true
---

# Generate an Interview LeetCode Video (`v4`)

This skill is **100% self-contained**: its bundled engine lives at `scripts/engine/interview_videos/v4/` inside this skill folder. Read [setup & rendering](references/rendering.md) (install `scripts/requirements.txt` + Playwright Chromium, `ffmpeg`/`ffprobe` on `PATH`, and pass `--provider edge` if Kokoro-82M is not installed locally) and [Drive delivery](references/drive.md). Run all `python -m ...` commands from `scripts/engine`.

Count defaults to `1`. If the user specifies `N`, generate `N` distinct LeetCode/DSA episodes, one slug at a time. Never edit existing flagship demos unless the user explicitly asks to revise them.

---

## 1. Output & Technical Contract

- **Video:** `1080×1920` (9:16), `60.0 fps`, `yuv420p` (`bt709`), H.264 + AAC, duration **`61.0–75.0s`** (`165–185` spoken words).
- **Audio:** `-16.0 LUFS` integrated, true peak `<= -1.0 dBFS`, Kokoro-82M (`0.6*am_michael+0.4*am_puck`, provider `kokoro`) or Edge-TTS fallback.
- **Stage & Safe Zones:** Pure **`#000000` OLED canvas**, zero host (`has_host=False`, `host_persona=None`). Every visible `[data-box]` MUST satisfy `x >= 44`, `x + w <= 1036`, `y >= 170`, `y + h <= 1520` with **`0` pairwise overlaps**, **`0` `svg_text_overlap`**, and **`0` `svg_text_clip`** (verified by `audit_frame_geometry`).
- **Spoiler-Free Opening & Prominent Animated Complexity Cards Rule:** **ZERO code card** (`compact_code` / `mystery_code`) and **ZERO `TIME` / `SPACE` Big-O pills or cards** during `hook`, `constraint`, `question`, and `pause_cta`. During the earned `complexity` cue, NEVER rely solely on tiny header pills at the top of the code card — display prominent, glowing, animated glass complexity cards right below the KPI (`live_equation` with `timeText`, `spaceText`, `timeBeat`, `spaceBeat`, `timeSubtitle`, `spaceSubtitle` or `mode="complexity"`, or standalone `complexity_cards` at `y=1005, height=265`, keeping `y2 <= 1290` above `synced_caption` at `y=1315`) so Time & Space complexity pop in large and unmistakable as spoken.
- **Valid `SFX_KINDS`:** `"pop"`, `"whoosh"`, `"tick"`, `"chime"`, `"thud"`, `"click"`, `"stamp"`, `"draw"`, `"riser"`.

---

## 2. Reusable DSA Visual Primitives (`stage_state["blocks"]`)

Any numeric prop supports deterministic keyframe animation via `{"from": a, "to": b, "beat": "<keyword_key>", "start": 0.0, "dur": 0.65}` (optional `"linear": True`, `"round": True`).

- **Top Headers & Strategy Comparison (`y=198..220`, `x=64`, `width=952`):**
  - `algo_header`: `title`, `premise`, `timeText`, `spaceText`, `timeTone` (`"alt"`), `spaceTone` (`"good"`), `showPills` (keep `False` until `complexity` beat; supports `pillsBeat`/`pillsAt`), `y=198`.
  - `compact_code`: `label`, `lines` (compact 4–8 line Python), `activeLines` (or `activeLineBeats`), `showComplexity` (keep `False` until `complexity` beat; supports `pillsBeat`/`pillsAt`), `timeText`, `spaceText`, `y=205`.
  - `strategy_bars`: `title`, `bars` (`[{"label", "value", "max", "tone", "note"}]`), `y=220`.
- **Center Interactive Algorithm Stage (`y=400..565`, `x=54..64`, `width=952..972`):**
  - `icon_street`: `items`, `iconType` (`"house"` etc.), `actorIdx`, `actorKind` (`"burglar"`), `alarmPair`, `alarmP`, `alarmLabel`, `dpSlots`, `dpFilledCount`, `activeIdx`, `showArcs`, `arcP`, `selectedIndices`, `trapIndices`, `dimmedIndices`, **`circularP`** (`0..1` bends linear street into circular ring with pulsing crimson `#1 <-> #N` alarm arc), `x=54`, `y=565`, `width=972`, `height=430`.
  - `coin_dp_sim`: `coins`, `target`, `activeCoins`, `dpSlots`, `dpFilledCount`, `activeAmount`, `showArcs`, `arcP`, `greedyPath`, `showGreedyFail`, `stampP`, **`bonusWaysMode`** (`True` for Part-II counting-ways outro), `bonusP` (`0..1`), `x=54`, `y=545`, `width=972`, `height=455`.
  - `matrix_grid`: `rows`, `cols`, `totalCount`, `cellStates`, `highlightCell`, `tasterCount` (or `tasterFrom`/`tasterTo`/`tasterBeat`), `activeTasters`, `sickTasters`, `rightCallout`, `compact`, `successBorder`, `sweepProgress`, `showBitWeights`, `sipBottle`, `sipBeamP`, `bitMaskTaster`, `bitMaskP`, `halvingStep`, `targetBottle`, `targetLockP`, `dimTastersFrom`, `ambientMode`, `x=64`, `y=400`, `width=952`, `height=505`.
  - `array_bars`: `heights`, `trappedByCol`, `leftIdx`, `rightIdx`, `leftMax`, `rightMax`, `showRain`, `rightCallout`, `traceSteps` (array of `{leftIdx, rightIdx, leftMax, rightMax, trappedByCol, rightCallout, beat?}` synced via `traceStepIdx`, per-step `beat`, or cue progress), `x=64`, `y=425`, `width=952`, `height=470`.
- **Lower Stage Counters, Equations, Complexity Cards, Captions & Code (`y=940..1025`, `x=64`, `width=952`):**
  - `algo_hero_counter`: `value`, `unit`, `beatAnchor`, `subStrip`, `accent`, `inPause`, `pauseProgress`, `pauseSeconds`, `y=945`, `height=310`.
  - `live_equation`: `mode` (`"counter"`/`"equation"`/`"branch"`/`"complexity"`), `equationTokens`, `equationResult`, `leftBranch`, `rightBranch`, **`branchSteps`** (array of `{leftBranch, rightBranch, heroValue, heroUnit}` synced to `branchStepIdx` or cue progress so per-step DP arithmetic updates live!), `heroValue`, `heroUnit`, `beatAnchor`, **`timeText`/`spaceText`/`timeBeat`/`spaceBeat`/`timeSubtitle`/`spaceSubtitle`** (prominent animated glowing glass complexity cards below the KPI or centered in `mode="complexity"`), **`stampText`** (`"GREEDY FAILS"`), `stampP` (or `stampBeat`/`stampAt`), `inPause`, `pauseProgress`, `pauseSeconds`, `y=1005..1025`, `height=265..285` (keep `y2 <= 1290`, leaving `>= 25px` gap above `synced_caption` at `y=1315`).
  - `complexity_cards`: standalone prominent animated glass Time & Space complexity cards (`title`, `timeText`, `spaceText`, `timeSubtitle`, `spaceSubtitle`, `timeBeat`, `spaceBeat`, `x=64`, `y=1005`, `width=952`, `height=265`).
  - `synced_caption`: `text`, `badge`, `font` (`"serif"`/`"sans"`), `fontSize` (`34`), `y=940..1315`, `height=68..72`.
  - `mystery_code`: `lines`, `activeLines` (or `activeLineBeats`), `revealMap` (supports `revealBeat`/`revealAt`), `vars`, `title`, `y=1018`, `height=435`.

---

## 3. Physical Realism & Living Motion Contract

Every LeetCode visual metaphor — whether trapping water, robbing houses, flooding islands, shrinking matrix boundaries, or propagating DP transitions — MUST feel like a tactile, living 60fps physical simulation rather than static flat UI blocks:

- **Tactile Material Separation:** Clearly distinguish solid obstacles/containers from active physical media:
  - *Solid obstacles & containers:* Render walls, terrain bars, stone/metal blocks, and dark circuit tiles with beveled charcoal/slate depth, crisp top highlights, and subtle structural shading so they read unmistakably as immovable matter.
  - *Active physical media:* Render dynamic elements with luminous, physically grounded shaders/layers — translucent liquid with animated dual-sine surface waves, bright specular meniscus foam, vertical depth gradients, caustic shimmer, and rising micro-bubbles (`array_bars` water); glowing crimson alarm ripples (`icon_street` houses); live BFS/DFS flood-fill waves (`matrix_grid` islands); and glowing pointers, trails, or Bezier dependency arcs (`coin_dp_sim` / DP stages). **NEVER render physical elements like water as flat solid rectangles.**
- **Continuous Living 60fps Motion:** Even during `hook`, `constraint`, `question`, and `pause_cta` setup/pause beats, keep the visual world subtly alive — e.g., falling diagonal storm raindrops (`showRain: True` for water problems), gentle ambient shimmer, ripple/wave phase, or breathing highlight glow continuously driven by `t`. Never freeze the stage into a dead still frame.
- **Spoiler-Free Full Problem Illustration:** When introducing a visual optimization or simulation problem (`hook`, `question`, `pause_cta`), visually display the *complete physical phenomenon* being asked about (e.g., rain falling and filling every trapped valley between the elevation bars, or islands glowing in an ocean) so viewers immediately understand what is being counted — while keeping the numeric answer (`?`), code card, and Big-O pills completely hidden. Mirror that visual explicitly in the spoken narration (`"Rain falls and fills every valley between these walls. Look at all the trapped water. How many total units fit?"`).
- **Step-Interpolated State Transitions + Sightlines + `+Δ` Pop Badges:** Whenever an algorithm updates state (`traceSteps`, `branchSteps`, or DP/pointer steps):
  - Smoothly interpolate `prevState -> nextState` over `stepP` (e.g., water levels rising smoothly into each trapped valley rather than snapping instantaneously).
  - Draw explicit algorithmic sightlines (`leftMax` / `rightMax` horizontal water-level lines, boundary brackets, or DP Bezier dependency arcs) so the viewer sees *why* each cell's value is locked in.
  - Pop floating `+Δ` badges (`+1`, `+2`, `+$8k`) right above the updated column/node at the exact moment of update, paired with crisp impact SFX (`pop` / `click` / `chime`).

---

## 4. High-Stakes FAANG Firm-Challenge Hook Bank (`< 4s`)

Rotate firms across episodes (never repeat the same firm back-to-back):
`Google`, `Amazon`, `Apple`, `Meta`, `Netflix`, `Stripe`, `OpenAI`, `Uber`, `Microsoft`.

Use one of these crisp `< 4s` hook templates in `hook` (`style="hook"`):
- **PREFERRED / DEFAULT (~70–80% of episodes):** `"{Firm} says that if you can solve this {problem}, you can work with us."`
- **Occasional variant (~20–30% of episodes):** `"{Firm} says that if you can't solve this {problem}, you don't have a place with us."`

---

## 5. Viral Topic Selection Rubric (Mandatory Pre-Flight Filter, >= 4/5)

Before drafting any LeetCode episode, score the candidate problem on these 5 criteria. **Reject any problem scoring below 4/5** (avoid dry boolean reachability problems like `Jump Game` that lack a visceral visual hook or numeric payoff):

1. **2-Second Physical Visual Metaphor:** A viewer scrolling muted grasps the puzzle in `< 2s` (water trapped between towers, islands in an ocean, houses along a street, colliding intervals, spiraling matrix, LRU cache slots).
2. **Sharp Intuition Trap / Brute-Force Shock:** A relatable naive, greedy, or `O(n^2)` approach visibly fails on screen, creating a genuine *"wait, why didn't that work?"* moment.
3. **High FAANG Prestige:** Recognizable interview classic frequently asked at Google, Meta, Amazon, Apple, Netflix, Stripe, or OpenAI.
4. **Tangible Numeric Payoff (Avoid Boolean `True`/`False`):** Delivers a concrete visual/numeric score (`6 units of water`, `49 max area`, `3 islands`, `duplicate = 3`, `$26k stolen`) rather than a flat `True`/`False` output.
5. **Iconic Part-II Follow-Up:** Has a natural, comment-worthy constraint twist for the animated outro (e.g., 2D elevation map, circular street, `O(1)` space, streaming updates).

### Curated Tier-1 Viral Backlog (Prioritize Unused Classics First)

- `Trapping Rain Water (#42)` — Two Pointers / Monotonic Stack (`array_bars` + `traceSteps`)
- `Container With Most Water (#11)` — Two Pointers (`array_bars`)
- `Find the Duplicate Number (#287)` — Floyd's Tortoise & Hare Cycle Detection
- `Spiral Matrix (#54)` — Boundary Shrinking Simulation (`matrix_grid`)
- `Number of Islands (#200)` — Grid BFS/DFS Flood Fill (`matrix_grid`)
- `LRU Cache (#146)` — Hash Map + Doubly Linked List
- `Largest Rectangle in Histogram (#84)` — Monotonic Stack (`array_bars`)
- `Merge Intervals (#56)` — Sweep Line / Sorting
- `Course Schedule (#207)` — Topological Sort / Cycle Detection
- `Single Number (#136)` — XOR Bit Cancellation

---

## 6. Mandatory 7-Beat Escalating Storyline (`61–75s`, `165–185` words)

Follow the validated `@algomindapp` **"Beat the Baseline"** escalation arc:

1. **`hook` + `constraint` (`0–11s`, `style="hook"` / `"explain"`):** FAANG firm-challenge hook + pure visual metaphor (`icon_street`, `coin_dp_sim`, `matrix_grid`, `array_bars`) + full spoiler-free physical illustration of the problem phenomenon (e.g., storm rain filling every trapped valley, red alarm ripples, poison shockwave) mirrored directly in the TTS narration. **ZERO numeric answer, ZERO code, ZERO Big-O pills.**
2. **`question` (`pause_after >= 1.00`, `inPause=False`) + `pause_cta` (`pause_after = 2.50..2.60`, `inPause=True`) (`11–18s`):** Crisp optimization goal -> dramatic breath -> `48px` centered radial countdown ring beneath giant `?` (`algo_hero_counter` or `live_equation`) with `tick` SFX anchored at `speech_end`.
3. **`trivial` (`18–25s`, `style="explain"`):** Trivial or brute-force baseline establishing `"X to beat"` (e.g., `$21k to beat`, `999 tasters to beat`, `O(n^2)`).
4. **`greedy_fail` (`25–33s`, `style="twist"`):** The intuitive greedy or heuristic trap (e.g., `"Always grab the biggest house first"` -> `$24k`, locking out `$6k + $7k`; or greedy coin `[4, 1, 1]` = `3` coins vs `[3, 3]` = `2` coins), stamped with crimson **`GREEDY FAILS`** (`stamp` SFX). *(If a problem has no greedy trap, debunk the intuitive suboptimal heuristic such as brute-force `O(n^2)` scanning or naive halving.)*
5. **`optimal_setup` + `optimal_trace` (`33–52s`, `style="explain"`):** Reveal compact optimal Python (`compact_code`) + continuous 60fps visual trace (Bezier DP arcs + step-synced `branchSteps`, two-pointer `array_bars` `traceSteps`, or binary halving box) culminating in the optimal payoff (`chime` SFX).
6. **`complexity` (`52–59s`, `style="explain"`, pre-cue `pause_after >= 0.65`, own `pause_after >= 0.85`):** Clean `>= 0.65s` breath before entering -> earned glowing animated Time & Space glass complexity cards pop in below the KPI (`live_equation` `timeText`/`spaceText`/`timeBeat`/`spaceBeat` or standalone `complexity_cards`, alongside optional header pills) so Big-O is unmistakable mid-screen.
7. **`outro` (`59–71s`, `style="outro"` -> speed `1.05`):** **Mandatory Animated Part-II / Constraint-Twist Bonus Question** (see Section 8).

---

## 7. Strict TTS Punctuation, Pause Engineering & Zero-Dash Rules (Enforced by `verify_script_punctuation`)

Every `CueSpec.text` is checked automatically by `interview_videos.v4.verify.verify_script_punctuation`. Follow these rules so Kokoro-82M delivers crisp, human-paced narration with zero robotic artifacts:

- **How Kokoro-82M Reads Punctuation:**
  - Periods (`.`) and question marks (`?`) produce crisp `350–550ms` breaths; commas (`,`) and colons (`:`) produce light `~100–200ms` micro-beats.
  - Long run-on sentences compress pauses into breathless speech. Keep every unpunctuated clause short and punchy (**8–13 words max** without `,`, `.`, `:`, `;`, `?`, `!`), place explicit punctuation at every rhetorical turn, and **NEVER** run a question straight into `"Pause and answer"` without a full `pause_after >= 1.00s`.
- **Zero-Tolerance Dash Ban:**
  - **NEVER** use `-`, `--`, `—`, or `–` anywhere in spoken `CueSpec.text` — including em-dashes (`—`), en-dashes (`–`), double-hyphens (`--`), spaced hyphens (` - `), leading/trailing hyphens (`- `, ` -`), numeric hyphens, or ranges (`20-40%`, `1-10` — write `"twenty to forty percent"`, `"one to ten"`).
  - The **ONLY** permitted hyphen is a single `-` strictly inside an alphabetic compound word (`(?<=[A-Za-z])-(?=[A-Za-z])`, e.g., `trade-off`, `rain-water`, `two-pointer`, `brute-force`, `one-by-one`).
- **TTS Phonetic Clarity (Anti-Slur Rules):**
  - Avoid consonant/sibilant clusters across word boundaries that Kokoro-82M can slur into different words — e.g., **NEVER** write `"brute force scans"` (slurs into `"scams"`); write `"the naive method checks"` or `"a simple loop checks"`. Similarly, avoid `"checks stacks"` -> `"checks the stack"`.
  - Spell out shorthand and dimensions phonetically in `CueSpec.text`: write `"one-dimensional"` / `"two-dimensional"` instead of `"one-D"` / `"two-D"`, `"order n squared"` or `"quadratic time"` instead of raw `"O(n^2)"`, and `"constant space"` / `"order one space"` instead of rushed symbols.
  - Read every spoken cue aloud mentally to verify zero homophone ambiguity before finalizing.
- **Mandatory Pause Cadence Table:**

| Cue / Transition | Required Setting | Hard Gate / Notes |
|---|---|---|
| `question` | `pause_after >= 1.00` | Hard gate `>= 0.90`; full beat before `"Pause and answer"` |
| `pause_cta` | `pause_after = 2.50..2.60` | Drives radial countdown ring + `tick` SFX at `speech_end` |
| Cue before `complexity` | `pause_after >= 0.65` | Clean breath before Big-O pills illuminate |
| Cue before `outro` | `pause_after >= 0.85` | Hard gate `>= 0.75`; clean separation before Part-II twist |
| `outro` | `style="outro"` | Locked to speed `1.05` in `voice.py` so closing challenge is never rushed |

---

## 8. Mandatory Animated Part-II Outro Contract

Every episode MUST end with a **concrete, solvable Part-II / constraint-twist bonus question** paired with a **live visual state mutation** (NEVER a static screen):
- Examples: `icon_street` animating `circularP: {"from": 0, "to": 1, "start": 0.2, "dur": 1.4}` (House Robber II circular street with `#1 <-> #8` crimson alarm arc); `coin_dp_sim` animating `bonusWaysMode=True, bonusP: {"from": 0, "to": 1}` (Coin Change II: total distinct ways); `matrix_grid` animating `dimTastersFrom=7` (2-day ternary encoding for 1,000 bottles).
- Invite viewers explicitly to comment their trick or answer.

---

## 9. Step-by-Step Production Workflow

1. **Idea & Deduplication:**
   - Load `scripts/engine/interview_videos/v4/idea_log.json` via `load_log`.
   - Pick an unused LeetCode/DSA problem & archetype (`dp_linear`, `dp_knapsack`, `two_pointers`, `binary_bits`, `sliding_window`, `graph_tree`, `monotonic_stack`) and compute `fp = fingerprint_episode("coding", archetype, topic_key)` from `interview_videos.v4.idea_log`. Confirm `not already_used(log, fp)`.
2. **Author Episode Module & Independent Oracle:**
   - Create `scripts/engine/interview_videos/v4/episodes/<slug>.py` defining `EPISODE = EpisodeSpec(slug=..., track="coding", has_host=False, host_persona=None, ...)` and a pluggable **`verify_payload(payload: dict) -> dict`** function that:
     - Verifies the optimal algorithm against an independent brute-force oracle across **`>= 500` seeded random test cases**.
     - Verifies the episode's exact trivial baseline, greedy-fail trap value (strictly worse than optimal), and every step in `branchSteps` / trace arrays.
     - Returns `{"answer": ..., ...}`.
   - Register `<slug>` in `scripts/engine/interview_videos/v4/episodes/__init__.py` (`EPISODES`).
   - Record the fingerprint with `append_idea(Path("scripts/engine/interview_videos/v4/idea_log.json"), "coding", slug, fp, source)`.
3. **Verify Algorithm, Punctuation & Tests (Hard Gate):**
   ```powershell
   python -m pytest interview_videos/v4/tests/ -q
   python -m interview_videos.v4.cli verify <slug>
   ```
   Both MUST pass before rendering.
4. **Geometry & Visual Frame Audit (Hard Gate):**
   - Confirm no other `interview_videos.v4.cli render` or `audit-frames` process is running.
   - Run:
     ```powershell
     python -m interview_videos.v4.cli audit-frames <slug> --safe-zones
     ```
   - Run `audit_frame_geometry` from `interview_videos.v4.renderer` against the generated `manifest.json` and confirm `violations == []`. Visually inspect `scripts/engine/interview_videos/v4/output/<slug>/qa_sheet.jpg` and `cover.jpg` (especially verifying zero code/Big-O spoilers in early panels and clean circular/bonus morph in the outro panel).
5. **Render 60fps 1080×1920 Master:**
   ```powershell
   python -m interview_videos.v4.cli render <slug> --fps 60 --workers 3
   ```
   Confirm probed duration is `61.0–75.0s` (`1080×1920`, `60.0fps`, `yuv420p`). If outside `61–75s`, adjust cues/pauses within the rules above and re-render.
6. **Write Companion Social Copy & Stop for Review:**
   - Beside `scripts/engine/interview_videos/v4/output/<slug>/demo.mp4`, write:
     - `caption.txt`: concise TikTok caption with FAANG hook + Part-II comment CTA + 4–6 relevant hashtags.
     - `youtube.txt`: line 1 = Shorts title (`<= 70` chars), blank line, then description with complexity summary, Part-II challenge CTA, and hashtags.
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
