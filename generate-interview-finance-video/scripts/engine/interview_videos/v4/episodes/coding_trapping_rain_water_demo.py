"""Flagship Coding Episode #04: Trapping Rain Water (LeetCode #42) — Two Pointers O(1) Space.

Spoiler-free @algomindapp structural flow (10 cues):
  1. hook: Google firm-challenge hook + 12 glowing elevation bars — ZERO code card, ZERO complexity pills.
  2. question: Giant '?' hero readout + real 1.05s dramatic pause (inPause=False).
  3. pause_cta: "Pause, and count your total." — centered 48px radial countdown ring + 4 tick SFX (2.55s).
  4. trivial: Compact 5-line brute-force card ("1 · brute force"); O(n^2) stamped with crimson "TLE".
  5. prefix_trap: Compact 5-line prefix/suffix-max card ("2 · prefix & suffix arrays"); O(n) time but O(n) SPACE.
  6. optimal_intuition: Compact 7-line two-pointer Python card ("3 · two pointers") with activeLineBeats;
     L and R at opposite ends, always advancing the shorter wall because the taller wall guarantees a seal.
  7. optimal_trace: Live traceSteps synced to trapping_rain_water_trace moving L/R inward and filling cyan
     water step-by-step alongside live branchSteps + activeLineBeats.
  8. payoff: Optimal 1 + 1 + 2 + 1 + 1 = 6 trapped units + chime SFX + real 0.70s pause before complexity.
  9. complexity: Earned TIME O(n) / SPACE O(1) pills illuminate on pillsBeat + real 0.90s pause before outro.
  10. outro: Animated Trapping Rain Water II 6x6 2D elevation terrain grid (matrix_grid) asking which
      data structure saves you in 2D.
"""

from __future__ import annotations

import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger
from interview_videos.v4.verify import (
    DEFAULT_TRAPPING_HEIGHTS,
    trap_rain_water_brute,
    trap_rain_water_two_pointer,
    trapping_rain_water_trace,
    verify_trapping_rain_water,
)

HEIGHTS: list[int] = list(DEFAULT_TRAPPING_HEIGHTS)  # [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
OPTIMAL_ANSWER: int = 6
FINAL_TRAPPED_BY_COL: list[int] = [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 0]

_RAW_TRACE: list[dict[str, Any]] = trapping_rain_water_trace(HEIGHTS)

_BRUTE_CODE_LINES: list[str] = [
    "def trap_brute(h):",
    "    water = 0",
    "    for i in range(len(h)):",
    "        wall = min(max(h[:i+1]), max(h[i:]))",
    "        water += max(0, wall - h[i])  # O(n^2) TLE",
]

_PREFIX_CODE_LINES: list[str] = [
    "def trap_prefix(h):",
    "    left_max  = prefix_max(h)   # O(n) memory",
    "    right_max = suffix_max(h)   # O(n) memory",
    "    return sum(min(l, r) - x",
    "               for l, r, x in zip(left_max, right_max, h))",
]

_OPTIMAL_CODE_LINES: list[str] = [
    "def trap(h):",
    "    l, r, w = 0, len(h) - 1, 0",
    "    lm, rm = h[l], h[r]",
    "    while l < r:",
    "        if lm <= rm: l += 1; lm = max(lm, h[l]); w += lm - h[l]",
    "        else:        r -= 1; rm = max(rm, h[r]); w += rm - h[r]",
    "    return w",
]


def _to_array_trace_step(step: dict[str, Any], *, beat: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "leftIdx": int(step["l"]),
        "rightIdx": int(step["r"]),
        "leftMax": int(step["l_max"]),
        "rightMax": int(step["r_max"]),
        "trappedByCol": list(step["trapped_by_col"]),
    }
    if beat is not None:
        out["beat"] = beat
    return out


_INTUITION_TRACE_STEPS: list[dict[str, Any]] = [
    _to_array_trace_step(_RAW_TRACE[0], beat="pointers"),
    _to_array_trace_step(_RAW_TRACE[1], beat="shorter"),
    _to_array_trace_step(_RAW_TRACE[2], beat="seal"),
]

_FULL_TRACE_STEPS: list[dict[str, Any]] = [
    _to_array_trace_step(step) for step in _RAW_TRACE
]

_TRACE_BRANCH_STEPS: list[dict[str, Any]] = [
    {
        "leftBranch": f"L={st['l']} (lm={st['l_max']})",
        "rightBranch": f"R={st['r']} (rm={st['r_max']})",
        "heroValue": int(st["water"]),
        "heroUnit": "units trapped so far",
    }
    for st in _RAW_TRACE
]


def _terrain_2d_cell_states(rows: int = 6, cols: int = 6) -> dict[str, str]:
    """Perimeter walls in gold enclosing an animated 2D water basin."""
    states: dict[str, str] = {}
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            if r == 0 or r == rows - 1 or c == 0 or c == cols - 1:
                states[str(idx)] = "gold"
            elif (r, c) in {(2, 2), (2, 3), (3, 2), (3, 3)}:
                states[str(idx)] = "default"
            else:
                states[str(idx)] = "default"
    return states


_TERRAIN_2D_CELL_STATES: dict[str, str] = _terrain_2d_cell_states(6, 6)


def _header_block(*, show_pills: bool = False) -> dict[str, Any]:
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": {
            "title": "Trapping Rain Water",
            "premise": "Elevation map [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]. How much rain is trapped?",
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
    left_max: int | None = None,
    right_max: int | None = None,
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
        "leftMax": left_max,
        "rightMax": right_max,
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


def _terrain_2d_grid_block() -> dict[str, Any]:
    return {
        "id": "terrain-2d-grid",
        "type": "matrix_grid",
        "props": {
            "rows": 6,
            "cols": 6,
            "totalCount": 36,
            "cellStates": dict(_TERRAIN_2D_CELL_STATES),
            "ambientMode": "wave",
            "rightCallout": {
                "kicker": "PART II · 2D",
                "bigText": "{gold:2D GRID}",
                "bigSize": 48,
                "subText": "Why do two pointers fail?",
                "monoText": "6 × 6 TERRAIN",
                "tone": "gold",
            },
            "x": 64,
            "y": 525,
            "width": 952,
            "height": 450,
            "enterP": 1.0,
        },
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
    """Construct the Trapping Rain Water flagship EpisodeSpec."""
    return EpisodeSpec(
        slug="coding_trapping_rain_water_demo",
        track="coding",
        title="Trapping Rain Water",
        badge="LeetCode #42 · Hard",
        has_host=False,
        host_persona=None,
        payload={
            "heights": list(HEIGHTS),
            "answer": OPTIMAL_ANSWER,
            "trapped_by_col": list(FINAL_TRAPPED_BY_COL),
            "trace_steps": list(_RAW_TRACE),
            "brute_code_lines": list(_BRUTE_CODE_LINES),
            "prefix_code_lines": list(_PREFIX_CODE_LINES),
            "optimal_code_lines": list(_OPTIMAL_CODE_LINES),
            "persistent_blocks": [],
            "cover_blocks": [
                _header_block(show_pills=False),
                _array_bars_block(
                    trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                    show_rain=True,
                ),
                _equation_block(
                    mode="counter",
                    hero_value="?",
                    hero_unit="units of rain trapped",
                    in_pause=False,
                ),
                _caption_block(
                    "Elevation map {gold:12 bars} · how much {alt:water} gets trapped?"
                ),
            ],
        },
        cover={
            "hook": "12 elevation bars. How many units of rain get trapped?",
        },
        cues=[
            CueSpec(
                id="hook",
                scene="hook",
                style="hook",
                text=(
                    "Google says that if you can solve this hard rain-water problem, "
                    "you can work with us. Rain falls and fills every valley between these twelve walls."
                ),
                pause_after=0.30,
                keywords={"rain": "Rain", "valleys": "valley"},
                sfx=[
                    SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                    SfxTrigger(kind="pop", anchor="valleys", offset=0.0, gain_db=-10.5),
                ],
                stage_state={
                    "blocks": [
                        _header_block(show_pills=False),
                        _array_bars_block(
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                            show_rain=True,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="12",
                            hero_unit="elevation bars",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Rain falls and fills every {alt:valley} between these {gold:12 walls.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="question",
                scene="question",
                style="explain",
                text="Look at all the trapped water. How many total units fit between these walls?",
                pause_after=1.05,
                keywords={"trapped": "trapped"},
                sfx=[
                    SfxTrigger(kind="pop", anchor="trapped", offset=0.0, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _header_block(show_pills=False),
                        _array_bars_block(
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                            show_rain=True,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="units of water trapped",
                            in_pause=False,
                        ),
                        _caption_block(
                            "How many total units of {alt:water} get trapped?"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="pause_cta",
                scene="pause_cta",
                style="explain",
                text="Pause, and count your total.",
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
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                            show_rain=True,
                        ),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="units of water trapped",
                            in_pause=True,
                        ),
                        _caption_block(
                            "Pause, and count your {gold:total.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="trivial",
                scene="trivial",
                style="explain",
                text=(
                    "The naive method checks left and right for every bar. "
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
                            label="1 · brute force",
                            lines=_BRUTE_CODE_LINES,
                            active_lines=[3, 4, 5],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            left_idx=5,
                            left_max=2,
                            right_max=3,
                            trapped_by_col=[0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0],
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
                            "Scanning left and right per bar costs {warn:O(n²) time.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="prefix_trap",
                scene="prefix_trap",
                style="twist",
                text=(
                    "Prefix and suffix arrays cut time to linear, "
                    "but waste O of n memory. Can we hit constant space?"
                ),
                pause_after=0.50,
                keywords={"linear": "linear", "memory": "memory", "constant": "constant"},
                sfx=[
                    SfxTrigger(kind="thud", anchor="memory", offset=0.0, gain_db=-11.0),
                    SfxTrigger(kind="pop", anchor="constant", offset=0.0, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="2 · prefix & suffix arrays",
                            lines=_PREFIX_CODE_LINES,
                            active_lines=[2, 3],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            left_max=3,
                            right_max=3,
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                        ),
                        _equation_block(
                            mode="counter",
                            beat_anchor="O(n²) TLE beaten",
                            hero_value="O(n)",
                            hero_unit="extra memory to beat",
                            stamp_text="O(n) SPACE",
                            stamp_beat="memory",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Prefix arrays run in {alt:O(n) time,} but waste {warn:O(n) space.}"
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
                    "Always move the shorter wall, because the taller wall guarantees a seal."
                ),
                pause_after=0.45,
                keywords={"pointers": "pointers", "shorter": "shorter", "seal": "seal"},
                sfx=[
                    SfxTrigger(kind="draw", anchor="pointers", offset=0.0, gain_db=-10.5),
                    SfxTrigger(kind="click", anchor="shorter", offset=0.0, gain_db=-10.0),
                    SfxTrigger(kind="pop", anchor="seal", offset=0.0, gain_db=-9.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[2, 3],
                            active_line_beats=[
                                {"beat": "pointers", "lines": [2, 3]},
                                {"beat": "shorter", "lines": [4, 5]},
                                {"beat": "seal", "lines": [5, 6]},
                            ],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            trace_steps=_INTUITION_TRACE_STEPS,
                        ),
                        _equation_block(
                            mode="branch",
                            beat_anchor="O(n) space to beat",
                            left_branch="lm <= rm: advance L",
                            right_branch="else: advance R",
                            hero_value="O(1)",
                            hero_unit="extra space",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Advance the {alt:shorter wall:} the taller side {gold:guarantees a seal.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="optimal_trace",
                scene="optimal_trace",
                style="explain",
                text=(
                    "Watch them close inward. Left traps one at index two, "
                    "sweeps the center basin for four, and right traps one at nine."
                ),
                pause_after=0.45,
                keywords={
                    "inward": "inward",
                    "two": "two",
                    "basin": "basin",
                    "nine": "nine",
                },
                sfx=[
                    SfxTrigger(kind="click", anchor="two", offset=0.0, gain_db=-10.0),
                    SfxTrigger(kind="pop", anchor="basin", offset=0.0, gain_db=-9.5),
                    SfxTrigger(kind="click", anchor="nine", offset=0.0, gain_db=-9.5),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[4],
                            active_line_beats=[
                                {"beat": "inward", "lines": [4]},
                                {"beat": "two", "lines": [5]},
                                {"beat": "basin", "lines": [5]},
                                {"beat": "nine", "lines": [6]},
                            ],
                            show_complexity=False,
                        ),
                        _array_bars_block(
                            trace_steps=_FULL_TRACE_STEPS,
                            trace_step_idx={
                                "from": 0,
                                "to": len(_FULL_TRACE_STEPS) - 1,
                                "start": 0.15,
                                "dur": 6.4,
                                "linear": True,
                                "round": True,
                            },
                        ),
                        _equation_block(
                            mode="branch",
                            beat_anchor="O(n) space to beat",
                            branch_steps=_TRACE_BRANCH_STEPS,
                            branch_step_idx={
                                "from": 0,
                                "to": len(_TRACE_BRANCH_STEPS) - 1,
                                "start": 0.15,
                                "dur": 6.4,
                                "linear": True,
                                "round": True,
                            },
                            left_branch="L=7 (lm=3)",
                            right_branch="R=7 (rm=3)",
                            hero_value=6,
                            hero_unit="units trapped so far",
                            in_pause=False,
                        ),
                        _caption_block(
                            "{alt:L} and {gold:R} close inward, filling {alt:6 cyan units.}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="payoff",
                scene="payoff",
                style="twist",
                text=(
                    "One plus one plus two plus one plus one equals six units. "
                    "Zero extra arrays."
                ),
                pause_after=0.70,
                keywords={"six": "six"},
                sfx=[
                    SfxTrigger(kind="chime", anchor="six", offset=0.0, gain_db=-8.5),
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
                            left_idx=7,
                            right_idx=7,
                            left_max=3,
                            right_max=3,
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                        ),
                        _equation_block(
                            mode="equation",
                            equation_tokens=["1", "+", "1", "+", "2", "+", "1", "+", "1"],
                            equation_result="6",
                            hero_value="6",
                            hero_unit="units of water trapped",
                            in_pause=False,
                        ),
                        _caption_block(
                            "Total trapped: {gold:6 units} with {good:zero extra arrays!}"
                        ),
                    ],
                },
            ),
            CueSpec(
                id="complexity",
                scene="complexity",
                style="explain",
                text=(
                    "Each pointer crosses once, "
                    "giving O of n time and O of one space."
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
                            left_idx=7,
                            right_idx=7,
                            left_max=3,
                            right_max=3,
                            trapped_by_col=list(FINAL_TRAPPED_BY_COL),
                        ),
                        _equation_block(
                            mode="equation",
                            equation_tokens=["1", "+", "1", "+", "2", "+", "1", "+", "1"],
                            equation_result="6",
                            hero_value="6",
                            hero_unit="units of water trapped",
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
                    "Now turn this one-dimensional skyline into a two-dimensional grid. "
                    "Why do two pointers break in two dimensions, "
                    "and which data structure saves you? Drop your answer below."
                ),
                pause_after=0.55,
                keywords={"grid": "grid", "structure": "structure"},
                sfx=[
                    SfxTrigger(kind="pop", anchor="grid", offset=0.0, gain_db=-10.5),
                    SfxTrigger(kind="click", anchor="structure", offset=0.0, gain_db=-10.0),
                ],
                stage_state={
                    "blocks": [
                        _compact_code_block(
                            label="3 · two pointers",
                            lines=_OPTIMAL_CODE_LINES,
                            active_lines=[1, 4, 7],
                            show_complexity=True,
                            time_text="TIME O(n)",
                            space_text="SPACE O(1)",
                        ),
                        _terrain_2d_grid_block(),
                        _equation_block(
                            mode="counter",
                            hero_value="?",
                            hero_unit="data structure for 2D terrain",
                            in_pause=False,
                        ),
                        _caption_block(
                            "In {gold:2D terrain,} which {alt:data structure} saves you?",
                            badge="BONUS",
                        ),
                    ],
                },
            ),
        ],
    )


EPISODE: EpisodeSpec = build_episode()


def _trap_prefix_max(heights: list[int]) -> int:
    """O(n) time, O(n) space prefix/suffix-max reference implementation."""
    n = len(heights)
    if n < 3:
        return 0
    left_max = [0] * n
    right_max = [0] * n
    cur = 0
    for i, h in enumerate(heights):
        if h > cur:
            cur = h
        left_max[i] = cur
    cur = 0
    for i in range(n - 1, -1, -1):
        if heights[i] > cur:
            cur = heights[i]
        right_max[i] = cur
    return sum(max(0, min(left_max[i], right_max[i]) - heights[i]) for i in range(n))


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Trapping Rain Water on canonical input + 500 seeded random elevation arrays."""
    data = payload if payload is not None else EPISODE.payload
    heights = [int(h) for h in data["heights"]]
    assert heights == list(DEFAULT_TRAPPING_HEIGHTS), (
        f"Unexpected heights: {heights}"
    )

    canonical_ans = verify_trapping_rain_water(heights)
    assert canonical_ans == 6 == int(data["answer"]), (
        f"Expected canonical answer 6, got {canonical_ans} (payload={data['answer']})"
    )

    # Verify prefix-max O(n) space implementation matches canonical answer
    prefix_ans = _trap_prefix_max(heights)
    assert prefix_ans == canonical_ans, (
        f"Prefix-max mismatch on canonical heights: {prefix_ans} != {canonical_ans}"
    )

    # Verify deterministic trace matches final trapped_by_col and answer
    trace = trapping_rain_water_trace(heights)
    assert trace[-1]["water"] == canonical_ans, (
        f"Trace final water {trace[-1]['water']} != {canonical_ans}"
    )
    assert trace[-1]["trapped_by_col"] == list(data["trapped_by_col"]), (
        f"Trace trapped_by_col mismatch: {trace[-1]['trapped_by_col']} != {data['trapped_by_col']}"
    )
    assert sum(trace[-1]["trapped_by_col"]) == canonical_ans

    # Cross-check two-pointer, prefix-max, and brute-force across 500 seeded random arrays
    rng = random.Random(20261228)
    trials = 500
    for trial in range(trials):
        n = rng.randint(0, 30)
        arr = [rng.randint(0, 12) for _ in range(n)]
        tp_val = trap_rain_water_two_pointer(arr)
        bf_val = trap_rain_water_brute(arr)
        pm_val = _trap_prefix_max(arr)
        assert tp_val == bf_val == pm_val, (
            f"Mismatch on trial {trial} ({arr}): tp={tp_val}, bf={bf_val}, prefix={pm_val}"
        )

    return {
        "heights": heights,
        "answer": f"{canonical_ans} units",
        "trapped_by_col": list(trace[-1]["trapped_by_col"]),
        "trace_len": len(trace),
        "random_trials": trials,
    }
