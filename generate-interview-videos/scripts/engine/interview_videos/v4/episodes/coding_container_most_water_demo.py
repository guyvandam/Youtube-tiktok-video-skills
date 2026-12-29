"""Flagship Coding Episode: Container With Most Water (LeetCode #11) — Two Pointers O(1) Space.

Spoiler-free @algomindapp structural flow (10 cues):
  1. hook: Amazon firm-challenge hook + 9 glowing vertical walls with animated liquid water basin —
     ZERO code card, ZERO complexity pills, ZERO numeric answer.
  2. question: Giant '?' hero readout + real 1.05s dramatic pause (inPause=False).
  3. pause_cta: "Pause, and find your best pair." — centered 48px radial countdown ring + 4 tick SFX (2.55s).
  4. trivial: Compact 5-line nested-loop card ("1 · nested loops"); O(n^2) stamped with crimson "TLE".
  5. greedy_trap: Compact 4-line tallest-two trap card ("2 · tallest pair trap"); picking 8 and 8
     yields 5 * 8 = 40, stamped with crimson "NOT OPTIMAL".
  6. optimal_intuition: Compact 7-line two-pointer Python card ("3 · two pointers") with activeLineBeats;
     L and R start at the widest gap, always shifting the shorter wall inward.
  7. optimal_trace: Live traceSteps synced to container_most_water_trace moving L/R inward and updating
     the animated liquid water basin alongside live branchSteps + activeLineBeats.
  8. payoff: Optimal 7 * min(8, 7) = 49 max area + chime SFX + real 0.70s pause before complexity.
  9. complexity: Earned TIME O(n) / SPACE O(1) pills illuminate on pillsBeat + real 0.90s pause before outro.
  10. outro: Animated Part-II twist — what if no taller wall may sit between the two chosen walls?
      Live traceSteps morph from (1, 8) (blocked by wall 6) to (1, 6) (unblocked) with callout card.
"""

from __future__ import annotations

import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

HEIGHTS: list[int] = [1, 8, 6, 2, 5, 4, 8, 3, 7]
OPTIMAL_ANSWER: int = 49
GREEDY_TRAP_ANSWER: int = 40


def max_area(heights: list[int]) -> int:
    """Compute maximum water container area in O(n) time and O(1) space."""
    l, r, best = 0, len(heights) - 1, 0
    while l < r:
        best = max(best, (r - l) * min(heights[l], heights[r]))
        if heights[l] < heights[r]:
            l += 1
        else:
            r -= 1
    return best


def max_area_brute(heights: list[int]) -> int:
    """Independent O(n^2) brute-force oracle for Container With Most Water."""
    n = len(heights)
    best = 0
    for i in range(n):
        for j in range(i + 1, n):
            area = (j - i) * min(heights[i], heights[j])
            if area > best:
                best = area
    return best


def tallest_two_trap(heights: list[int]) -> tuple[int, int, int]:
    """Suboptimal greedy heuristic: pick the two tallest walls regardless of width."""
    if len(heights) < 2:
        return (0, 0, 0)
    idx_pair = sorted(range(len(heights)), key=heights.__getitem__)[-2:]
    i, j = min(idx_pair), max(idx_pair)
    return (i, j, (j - i) * min(heights[i], heights[j]))


def _container_fill(heights: list[int], left_idx: int, right_idx: int) -> list[int]:
    """Compute per-column liquid water heights filling the basin between left_idx and right_idx."""
    n = len(heights)
    out = [0] * n
    if left_idx < 0 or right_idx >= n or left_idx >= right_idx:
        return out
    level = min(heights[left_idx], heights[right_idx])
    for i in range(left_idx + 1, right_idx):
        out[i] = max(0, level - heights[i])
    return out


def container_most_water_trace(heights: list[int]) -> list[dict[str, Any]]:
    """Precompute the deterministic two-pointer trace for Container With Most Water."""
    n = len(heights)
    if n < 2:
        return []
    l, r, best = 0, n - 1, 0
    steps: list[dict[str, Any]] = []
    while l < r:
        width = r - l
        level = min(heights[l], heights[r])
        area = width * level
        if area > best:
            best = area
        steps.append(
            {
                "l": l,
                "r": r,
                "hl": heights[l],
                "hr": heights[r],
                "width": width,
                "level": level,
                "area": area,
                "best": best,
                "water_by_col": _container_fill(heights, l, r),
            }
        )
        if heights[l] < heights[r]:
            l += 1
        else:
            r -= 1
    return steps


_RAW_TRACE: list[dict[str, Any]] = container_most_water_trace(HEIGHTS)

# Spoiler-free opening basin (walls 2 and 6 -> width 4, level 6; does not reveal 40 or 49)
_DEMO_BASIN_WATER: list[int] = _container_fill(HEIGHTS, 2, 6)
_TRIVIAL_BASIN_WATER: list[int] = _container_fill(HEIGHTS, 0, 8)
_GREEDY_BASIN_WATER: list[int] = _container_fill(HEIGHTS, 1, 6)
_OPTIMAL_BASIN_WATER: list[int] = _container_fill(HEIGHTS, 1, 8)

_BRUTE_CODE_LINES: list[str] = [
    "def max_area_brute(h):",
    "    best = 0",
    "    for i in range(len(h)):  # O(n^2) TLE",
    "        for j in range(i + 1, len(h)):",
    "            best = max(best, (j - i) * min(h[i], h[j]))",
]

_GREEDY_CODE_LINES: list[str] = [
    "def tallest_two_trap(h):",
    "    i, j = sorted(range(len(h)), key=h.__getitem__)[-2:]",
    "    # picks wall 1 (h=8) and wall 6 (h=8)",
    "    return abs(j - i) * min(h[i], h[j])  # 5 * 8 = 40",
]

_OPTIMAL_CODE_LINES: list[str] = [
    "def max_area(h):",
    "    l, r, best = 0, len(h) - 1, 0",
    "    while l < r:",
    "        best = max(best, (r - l) * min(h[l], h[r]))",
    "        if h[l] < h[r]: l += 1",
    "        else:           r -= 1",
    "    return best",
]


def _to_array_trace_step(step: dict[str, Any], *, beat: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "leftIdx": int(step["l"]),
        "rightIdx": int(step["r"]),
        "trappedByCol": list(step["water_by_col"]),
    }
    if beat is not None:
        out["beat"] = beat
    return out


_INTUITION_TRACE_STEPS: list[dict[str, Any]] = [
    _to_array_trace_step(_RAW_TRACE[0], beat="pointers"),
    _to_array_trace_step(_RAW_TRACE[1], beat="shorter"),
    _to_array_trace_step(_RAW_TRACE[2], beat="limit"),
]

_FULL_TRACE_STEPS: list[dict[str, Any]] = [
    _to_array_trace_step(step) for step in _RAW_TRACE
]

_TRACE_BRANCH_STEPS: list[dict[str, Any]] = [
    {
        "leftBranch": f"L={st['l']} (h={st['hl']}), R={st['r']} (h={st['hr']})",
        "rightBranch": f"area = {st['width']} × {st['level']} = {st['area']}",
        "heroValue": int(st["best"]),
        "heroUnit": "best area so far",
    }
    for st in _RAW_TRACE
]

_OUTRO_TRACE_STEPS: list[dict[str, Any]] = [
    {
        "leftIdx": 1,
        "rightIdx": 8,
        "trappedByCol": list(_OPTIMAL_BASIN_WATER),
        "beat": "twist",
    },
    {
        "leftIdx": 1,
        "rightIdx": 6,
        "trappedByCol": list(_GREEDY_BASIN_WATER),
        "beat": "break",
    },
]


def _header_block(*, show_pills: bool = False) -> dict[str, Any]:
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": {
            "title": "Container With Most Water",
            "premise": "Heights [1, 8, 6, 2, 5, 4, 8, 3, 7]. Pick two walls for maximum area.",
            "timeText": "O(n)",
            "spaceText": "O(1)",
            "showPills": show_pills,
            "x": 64,
            "y": 198,
            "width": 952,
        },
    }


def _compact_code_block(
    *,
    label: str,
    lines: list[str],
    active_lines: list[int] | None = None,
    active_line_beats: list[dict[str, Any]] | None = None,
    show_complexity: bool = False,
    pills_beat: str | None = None,
    time_text: str = "TIME O(n)",
    space_text: str = "SPACE O(1)",
    enter_p: float | dict[str, Any] = 1.0,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "label": label,
        "lines": lines,
        "activeLines": active_lines or [],
        "showComplexity": show_complexity,
        "timeText": time_text,
        "spaceText": space_text,
        "x": 64,
        "y": 205,
        "width": 952,
        "enterP": enter_p,
    }
    if active_line_beats is not None:
        props["activeLineBeats"] = active_line_beats
    if pills_beat is not None:
        props["pillsBeat"] = pills_beat
    return {
        "id": "compact-code",
        "type": "compact_code",
        "props": props,
    }


def _array_bars_block(
    *,
    trapped_by_col: list[int | float] | None = None,
    show_rain: bool = False,
    left_idx: int = -1,
    right_idx: int = -1,
    trace_steps: list[dict[str, Any]] | None = None,
    trace_step_idx: int | float | dict[str, Any] | None = None,
    right_callout: dict[str, Any] | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "heights": list(HEIGHTS),
        "trappedByCol": trapped_by_col if trapped_by_col is not None else [0] * len(HEIGHTS),
        "showRain": show_rain,
        "leftIdx": left_idx,
        "rightIdx": right_idx,
        "leftMax": None,
        "rightMax": None,
        "x": 64,
        "y": 525,
        "width": 952,
        "height": 450,
        "enterP": 1.0,
    }
    if trace_steps is not None:
        props["traceSteps"] = trace_steps
    if trace_step_idx is not None:
        props["traceStepIdx"] = trace_step_idx
    if right_callout is not None:
        props["rightCallout"] = right_callout
    return {
        "id": "array-bars",
        "type": "array_bars",
        "props": props,
    }


def _equation_block(
    *,
    mode: str = "counter",
    equation_tokens: list[str] | None = None,
    equation_result: str = "",
    left_branch: str = "",
    right_branch: str = "",
    branch_steps: list[dict[str, Any]] | None = None,
    branch_step_idx: int | float | dict[str, Any] | None = None,
    hero_value: str | int | dict[str, Any] = "",
    hero_unit: str = "",
    beat_anchor: str = "",
    time_text: str = "",
    space_text: str = "",
    time_beat: str | None = None,
    space_beat: str | None = None,
    time_subtitle: str = "",
    space_subtitle: str = "",
    stamp_text: str = "",
    stamp_p: float | dict[str, Any] | None = None,
    stamp_beat: str | None = None,
    in_pause: bool = False,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "mode": mode,
        "equationTokens": equation_tokens or [],
        "equationResult": equation_result,
        "leftBranch": left_branch,
        "rightBranch": right_branch,
        "heroValue": hero_value,
        "heroUnit": hero_unit,
        "beatAnchor": beat_anchor,
        "stampText": stamp_text,
        "inPause": in_pause,
        "x": 64,
        "y": 1005,
        "width": 952,
        "height": 265,
        "enterP": 1.0,
    }
    if time_text:
        props["timeText"] = time_text
    if space_text:
        props["spaceText"] = space_text
    if time_beat is not None:
        props["timeBeat"] = time_beat
    if space_beat is not None:
        props["spaceBeat"] = space_beat
    if time_subtitle:
        props["timeSubtitle"] = time_subtitle
    if space_subtitle:
        props["spaceSubtitle"] = space_subtitle
    if stamp_p is not None:
        props["stampP"] = stamp_p
    if stamp_beat is not None:
        props["stampBeat"] = stamp_beat
    if branch_steps is not None:
        props["branchSteps"] = branch_steps
    if branch_step_idx is not None:
        props["branchStepIdx"] = branch_step_idx
    return {
        "id": "live-equation",
        "type": "live_equation",
        "props": props,
    }


def _caption_block(text: str, *, badge: str = "") -> dict[str, Any]:
    return {
        "id": "synced-caption",
        "type": "synced_caption",
        "props": {
            "text": text,
            "badge": badge,
            "font": "serif",
            "fontSize": 34,
            "x": 64,
            "y": 1315,
            "width": 952,
            "height": 72,
        },
    }


def build_episode() -> EpisodeSpec:
    """Construct the Container With Most Water EpisodeSpec."""
    return EpisodeSpec(
        slug="coding_container_most_water_demo",
        track="coding",
        title="Container With Most Water",
        badge="LeetCode #11 · Medium",
        has_host=False,
        host_persona=None,
        payload={
            "heights": list(HEIGHTS),
            "answer": OPTIMAL_ANSWER,
            "greedy_trap_answer": GREEDY_TRAP_ANSWER,
            "optimal_pair": [1, 8],
            "greedy_pair": [1, 6],
            "trace_steps": list(_RAW_TRACE),
            "brute_code_lines": list(_BRUTE_CODE_LINES),
            "greedy_code_lines": list(_GREEDY_CODE_LINES),
            "optimal_code_lines": list(_OPTIMAL_CODE_LINES),
            "persistent_blocks": [],
            "cover_blocks": [
                _header_block(show_pills=False),
                _array_bars_block(
                    left_idx=2,
                    right_idx=6,
                    trapped_by_col=list(_DEMO_BASIN_WATER),
                    show_rain=False,
                ),
                _equation_block(
                    mode="counter",
                    hero_value="?",
                    hero_unit="maximum water area",
                    in_pause=False,
                ),
                _caption_block(
                    "9 vertical walls · what is the {alt:maximum water} area?"
                ),
            ],
        },
        cover={
            "hook": "9 vertical walls. Which two hold the most water?",
        },
        cues=[
            CueSpec(
                id="hook",
                scene="hook",
                style="hook",
                text=(
                    "Amazon says that if you can solve this container water problem, "
                    "you can work with us. Pick two walls from these nine heights, "
                    "and fill the basin."
                ),
                pause_after=0.30,
                keywords={"walls": "walls", "basin": "basin"},
                sfx=[
                    SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                    SfxTrigger(kind="pop", anchor="basin", offset=0.0, gain_db=-10.5),
                ],
                stage_state={
                    "blocks": [
                        _header_block(show_pills=False),
                        _array_bars_block(
                            left_idx=2,
                            right_idx=6,
                            trapped_by_col=list(_DEMO_BASIN_WATER),
                            show_rain=False,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="9",
                            hero_unit="vertical walls",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Pick {gold:two walls} from these nine heights, and fill the {alt:basin.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="question",
                scene="question",
                style="explain",
                text=(
                    "Area equals width times the shorter wall. "
                    "What is the maximum water area you can hold?"
                ),
                pause_after=1.05,
                keywords={"shorter": "shorter", "maximum": "maximum"},
                sfx=[
                    SfxTrigger(kind="pop", anchor="maximum", offset=0.0, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _header_block(show_pills=False),
                        _array_bars_block(
                            left_idx=2,
                            right_idx=6,
                            trapped_by_col=list(_DEMO_BASIN_WATER),
                            show_rain=False,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="maximum water area",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Width × {alt:shorter wall} · what is the {gold:maximum area?}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="pause_cta",
                scene="pause_cta",
                style="explain",
                text="Pause, and find your best pair.",
                pause_after=2.55,
                sfx=[
                    SfxTrigger(kind="tick", anchor="speech_end", offset=0.20, gain_db=-11.0),
                    SfxTrigger(kind="tick", anchor="speech_end", offset=0.85, gain_db=-11.0),
                    SfxTrigger(kind="tick", anchor="speech_end", offset=1.50, gain_db=-11.0),
                    SfxTrigger(kind="tick", anchor="speech_end", offset=2.15, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _header_block(show_pills=False),
                        _array_bars_block(
                            left_idx=2,
                            right_idx=6,
                            trapped_by_col=list(_DEMO_BASIN_WATER),
                            show_rain=False,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="maximum water area",
                            in_pause=True,
                        ),
                        _caption_block(
                            "Pause, and find your {gold:best pair.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="trivial",
                scene="trivial",
                style="explain",
                text=(
                    "A nested loop checks every pair of walls. "
                    "That takes quadratic time, and times out."
                ),
                pause_after=0.45,
                keywords={"quadratic": "quadratic", "times_out": "times out"},
                sfx=[
                    SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                    SfxTrigger(kind="stamp", anchor="times_out", offset=0.0, gain_db=-8.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="1 · nested loops",
                            lines=_BRUTE_CODE_LINES,
                            active_lines=[3, 4, 5],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            left_idx=0,
                            right_idx=8,
                            trapped_by_col=list(_TRIVIAL_BASIN_WATER),
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="O(n²)",
                            hero_unit="time complexity",
                            stamp_text="TLE",
                            stamp_beat="times_out",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Checking every pair of walls costs {warn:O(n²) time.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="greedy_trap",
                scene="greedy_trap",
                style="twist",
                text=(
                    "Picking the two tallest walls looks tempting. "
                    "Eight and eight span width five, giving forty, which misses wider walls."
                ),
                pause_after=0.50,
                keywords={"tallest": "tallest", "forty": "forty", "wider": "wider"},
                sfx=[
                    SfxTrigger(kind="thud", anchor="forty", offset=0.0, gain_db=-11.0),
                    SfxTrigger(kind="stamp", anchor="wider", offset=0.0, gain_db=-8.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="2 · tallest pair trap",
                            lines=_GREEDY_CODE_LINES,
                            active_lines=[2, 4],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            left_idx=1,
                            right_idx=6,
                            trapped_by_col=list(_GREEDY_BASIN_WATER),
                        ),
                        _equation_block(
                            mode="counter",
                            beat_anchor="O(n²) TLE beaten",
                            hero_value="40",
                            hero_unit="5 × 8 area to beat",
                            stamp_text="NOT OPTIMAL",
                            stamp_beat="wider",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Two tallest walls give {warn:5 × 8 = 40:} width matters too."
                        ),
                    ],
                },
            ),
            CueSpec(
                id="optimal_intuition",
                scene="optimal_intuition",
                style="explain",
                text=(
                    "Put left and right pointers at both ends. "
                    "Always move the shorter wall inward, "
                    "because the taller wall never raises the limit."
                ),
                pause_after=0.45,
                keywords={"pointers": "pointers", "shorter": "shorter", "limit": "limit"},
                sfx=[
                    SfxTrigger(kind="draw", anchor="pointers", offset=0.0, gain_db=-10.5),
                    SfxTrigger(kind="click", anchor="shorter", offset=0.0, gain_db=-10.0),
                    SfxTrigger(kind="pop", anchor="limit", offset=0.0, gain_db=-9.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[2],
                            active_line_beats=[
                                {"beat": "pointers", "lines": [2]},
                                {"beat": "shorter", "lines": [4, 5]},
                                {"beat": "limit", "lines": [5, 6]},
                            ],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            trace_steps=_INTUITION_TRACE_STEPS,
                        ),
                        _equation_block(
                            mode="branch",
                            beat_anchor="area 40 to beat",
                            left_branch="h[L] < h[R]: L += 1",
                            right_branch="else: R -= 1",
                            hero_value="O(1)",
                            hero_unit="extra space",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Move the {alt:shorter wall:} shifting the taller wall {gold:can never win.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="optimal_trace",
                scene="optimal_trace",
                style="explain",
                text=(
                    "Watch them squeeze inward. Left leaves height one, hits eight, "
                    "and pairs with height seven at width seven."
                ),
                pause_after=0.45,
                keywords={
                    "inward": "inward",
                    "one": "one",
                    "eight": "eight",
                    "seven": "seven",
                },
                sfx=[
                    SfxTrigger(kind="click", anchor="one", offset=0.0, gain_db=-10.0),
                    SfxTrigger(kind="pop", anchor="eight", offset=0.0, gain_db=-9.5),
                    SfxTrigger(kind="click", anchor="seven", offset=0.0, gain_db=-9.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[3],
                            active_line_beats=[
                                {"beat": "inward", "lines": [3]},
                                {"beat": "one", "lines": [5]},
                                {"beat": "eight", "lines": [4]},
                                {"beat": "seven", "lines": [6]},
                            ],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            trace_steps=_FULL_TRACE_STEPS,
                            trace_step_idx={
                                "from": 0,
                                "to": len(_FULL_TRACE_STEPS) - 1,
                                "start": 0.15,
                                "dur": 5.8,
                                "linear": True,
                                "round": True,
                            },
                        ),
                        _equation_block(
                            mode="branch",
                            beat_anchor="area 40 to beat",
                            branch_steps=_TRACE_BRANCH_STEPS,
                            branch_step_idx={
                                "from": 0,
                                "to": len(_TRACE_BRANCH_STEPS) - 1,
                                "start": 0.15,
                                "dur": 5.8,
                                "linear": True,
                                "round": True,
                            },
                            left_branch="L=1 (h=8), R=8 (h=7)",
                            right_branch="area = 7 × 7 = 49",
                            hero_value=49,
                            hero_unit="best area so far",
                            in_pause=False,
                        ),
                        _caption_block(
                            "{alt:L} and {gold:R} squeeze inward, locking {alt:max area 49.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="payoff",
                scene="payoff",
                style="twist",
                text=(
                    "Width seven times height seven equals forty-nine, "
                    "beating the tallest pair by nine."
                ),
                pause_after=0.70,
                keywords={"forty_nine": "forty-nine"},
                sfx=[
                    SfxTrigger(kind="chime", anchor="forty_nine", offset=0.0, gain_db=-8.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[7],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            left_idx=1,
                            right_idx=8,
                            trapped_by_col=list(_OPTIMAL_BASIN_WATER),
                        ),
                        _equation_block(
                            mode="equation",
                            equation_tokens=["7", "×", "min(8, 7)"],
                            equation_result="49",
                            hero_value="49",
                            hero_unit="maximum water area",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Optimal container: {gold:7 × 7 = 49,} beating {good:40 by 9!}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="complexity",
                scene="complexity",
                style="explain",
                text=(
                    "Each wall is visited once, "
                    "giving linear time and constant space."
                ),
                pause_after=0.90,
                keywords={"time": "time", "space": "space"},
                sfx=[
                    SfxTrigger(kind="pop", anchor="time", offset=0.0, gain_db=-10.5),
                    SfxTrigger(kind="click", anchor="space", offset=0.0, gain_db=-10.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[2, 3, 4, 5, 6, 7],
                            show_complexity=False,
                            pills_beat="time",
                            time_text="TIME O(n)",
                            space_text="SPACE O(1)",
                        ),
                        _array_bars_block(
                            left_idx=1,
                            right_idx=8,
                            trapped_by_col=list(_OPTIMAL_BASIN_WATER),
                        ),
                        _equation_block(
                            mode="equation",
                            equation_tokens=["7", "×", "min(8, 7)"],
                            equation_result="49",
                            hero_value="49",
                            hero_unit="maximum water area",
                            time_text="O(n)",
                            space_text="O(1)",
                            time_beat="time",
                            space_beat="space",
                            time_subtitle="single two-pointer pass",
                            space_subtitle="two index pointers",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Complexity: {alt:O(n) time} and {good:O(1) space.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="outro",
                scene="outro",
                style="outro",
                text=(
                    "Now add one twist: no taller wall can sit between your two walls. "
                    "Does two-pointer still hold, or does it break? Drop your answer below."
                ),
                pause_after=0.55,
                keywords={"twist": "twist", "break": "break"},
                sfx=[
                    SfxTrigger(kind="pop", anchor="twist", offset=0.0, gain_db=-10.5),
                    SfxTrigger(kind="click", anchor="break", offset=0.0, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[1, 3, 7],
                            show_complexity=True,
                            time_text="TIME O(n)",
                            space_text="SPACE O(1)",
                        ),
                        _array_bars_block(
                            trace_steps=_OUTRO_TRACE_STEPS,
                            right_callout={
                                "kicker": "PART II · TWIST",
                                "bigText": "{gold:NO TALLER}",
                                "bigSize": 44,
                                "subText": "Wall 6 blocks pair (1, 8)!",
                                "monoText": "HOLD OR BREAK?",
                                "tone": "gold",
                            },
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="does two-pointer still hold?",
                            in_pause=False,
                        ),
                        _caption_block(
                            "With {gold:no taller wall inside,} does two-pointer {alt:hold or break?}",
                            badge="BONUS",
                        ),
                    ],
                },
            ),
        ],
    )


EPISODE: EpisodeSpec = build_episode()


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Container With Most Water on canonical input + 500 seeded random arrays."""
    data = payload if payload is not None else EPISODE.payload
    heights = [int(h) for h in data["heights"]]
    assert heights == list(HEIGHTS), f"Unexpected heights: {heights}"

    canonical_tp = max_area(heights)
    canonical_bf = max_area_brute(heights)
    assert canonical_tp == canonical_bf == 49 == int(data["answer"]), (
        f"Canonical answer mismatch: tp={canonical_tp}, bf={canonical_bf}, payload={data['answer']}"
    )

    # Verify greedy tallest-two trap is strictly worse than optimal
    g_i, g_j, greedy_val = tallest_two_trap(heights)
    assert (g_i, g_j) == (1, 6) and greedy_val == 40 == int(data["greedy_trap_answer"]), (
        f"Greedy trap mismatch: pair=({g_i}, {g_j}), val={greedy_val}"
    )
    assert greedy_val < canonical_tp

    # Verify deterministic trace matches optimal answer and every step's area calculation
    trace = container_most_water_trace(heights)
    assert len(trace) == len(heights) - 1
    assert trace[-1]["best"] == canonical_tp, (
        f"Trace best {trace[-1]['best']} != {canonical_tp}"
    )
    for step in trace:
        expected_area = (step["r"] - step["l"]) * min(heights[step["l"]], heights[step["r"]])
        assert step["area"] == expected_area, (
            f"Step area mismatch at L={step['l']}, R={step['r']}: {step['area']} != {expected_area}"
        )

    # Cross-check two-pointer max_area against O(n^2) brute-force oracle across 500 seeded random arrays
    rng = random.Random(20261228)
    trials = 500
    for trial in range(trials):
        n = rng.randint(0, 35)
        arr = [rng.randint(0, 20) for _ in range(n)]
        tp_val = max_area(arr)
        bf_val = max_area_brute(arr)
        assert tp_val == bf_val, (
            f"Mismatch on trial {trial} ({arr}): tp={tp_val}, bf={bf_val}"
        )

    return {
        "heights": heights,
        "answer": f"{canonical_tp} max area",
        "greedy_trap": f"{greedy_val} (walls {g_i} & {g_j})",
        "trace_len": len(trace),
        "random_trials": trials,
    }
