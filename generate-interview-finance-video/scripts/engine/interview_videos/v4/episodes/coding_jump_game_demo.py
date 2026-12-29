"""Flagship Coding Episode #04: Jump Game (LeetCode #55) — One-Pass Greedy Reachability.

Spoiler-free @algomindapp structural flow (10 cues):
  1. hook: Meta firm-challenge hook + array [2, 3, 1, 1, 4] — ZERO code card, ZERO Big-O pills.
  2. question: Giant '?' hero readout ("Can you reach the end?") + real 1.05s dramatic pause.
  3. pause_cta: "Pause, and find the fastest strategy." — centered 48px radial countdown ring + 4 tick SFX (2.55s).
  4. trivial: Compact 4-line brute-force recursion card ("1 · brute-force recursion");
     exponential O(2^n) explosion slammed with crimson "TLE · FAILED" stamp.
  5. dp_or_trap: Classic trap [3, 2, 1, 0, 4] where every path lands on the zero dead-end at index 3,
     leaving index 4 unreachable, with crimson alarm ripples + "DEAD-END" stamp.
  6. optimal_intuition: Clean 6-line Python canJump(nums) ("3 · one-pass greedy") tracking one integer:
     farthest = max(farthest, i + jump); if i > farthest: return False.
  7. code_trace: Synchronized activeLineBeats + live farthest pointer trace across [2, 3, 1, 1, 4]
     with step-synced branchSteps showing farthest jumping to 4 at index 1.
  8. payoff: Loop finishes cleanly without stranding i -> return True + chime SFX + 0.70s breath.
  9. complexity: Earned TIME O(n) / SPACE O(1) pills illuminate on the code card + 0.90s breath before outro.
  10. outro: Animated Jump Game II bonus twist (minimum jumps with jump-range window diagram).
"""

from __future__ import annotations

from collections import deque
import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

REACHABLE_NUMS: list[int] = [2, 3, 1, 1, 4]
TRAPPED_NUMS: list[int] = [3, 2, 1, 0, 4]
REACHABLE_FARTHEST: list[int] = [2, 4, 4, 4, 8]
TRAPPED_FARTHEST: list[int | str] = [3, 3, 3, 3, "X"]
OPTIMAL_ANSWER: bool = True
TRAPPED_ANSWER: bool = False
JUMP_GAME_II_MIN_JUMPS: int = 2

_REACHABLE_ITEMS: list[dict[str, Any]] = [
    {"label": str(val), "value": val, "index": idx}
    for idx, val in enumerate(REACHABLE_NUMS)
]

_TRAPPED_ITEMS: list[dict[str, Any]] = [
    {"label": str(val), "value": val, "index": idx}
    for idx, val in enumerate(TRAPPED_NUMS)
]

_BRUTE_CODE_LINES: list[str] = [
    "def dfs(i, nums):",
    "    if i >= len(nums) - 1: return True",
    "    return any(dfs(i + k, nums) for k in range(1, nums[i] + 1))",
    "    # O(2^n) exponential branches -> TLE",
]

_DP_TRAP_CODE_LINES: list[str] = [
    "def canJump_dp(nums):",
    "    dp = [False] * len(nums); dp[0] = True",
    "    for i in range(1, len(nums)):",
    "        dp[i] = any(dp[j] and j + nums[j] >= i for j in range(i))",
    "    return dp[-1]  # O(n^2) time; [3,2,1,0,4] -> False",
]

_GREEDY_CODE_LINES: list[str] = [
    "def canJump(nums):",
    "    farthest = 0",
    "    for i, jump in enumerate(nums):",
    "        if i > farthest: return False",
    "        farthest = max(farthest, i + jump)",
    "    return True",
]

_TRACE_BRANCH_STEPS: list[dict[str, Any]] = [
    {
        "leftBranch": "i = 0 <= farthest (0)",
        "rightBranch": "max(0, 0 + 2) = 2",
        "heroValue": 2,
        "heroUnit": "farthest index after i = 0",
    },
    {
        "leftBranch": "i = 1 <= farthest (2)",
        "rightBranch": "max(2, 1 + 3) = 4",
        "heroValue": 4,
        "heroUnit": "farthest index reaches end (4)",
    },
    {
        "leftBranch": "i = 2 <= farthest (4)",
        "rightBranch": "max(4, 2 + 1) = 4",
        "heroValue": 4,
        "heroUnit": "farthest index stays 4",
    },
    {
        "leftBranch": "i = 3 <= farthest (4)",
        "rightBranch": "max(4, 3 + 1) = 4",
        "heroValue": 4,
        "heroUnit": "farthest index stays 4",
    },
    {
        "leftBranch": "i = 4 <= farthest (4)",
        "rightBranch": "max(4, 4 + 4) = 8",
        "heroValue": "True",
        "heroUnit": "last index 4 reached",
    },
]


def _header_block(*, show_pills: bool = False) -> dict[str, Any]:
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": {
            "title": "Jump Game",
            "premise": "Each number is your max jump length. Can you reach the last index?",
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


def _array_street_block(
    *,
    items: list[dict[str, Any]] | None = None,
    alarm_pair: list[int] | None = None,
    alarm_p: float | dict[str, Any] = 0.0,
    alarm_label: str = "",
    dp_slots: list[Any] | None = None,
    dp_filled_count: int | float | dict[str, Any] = 0,
    active_idx: int | float | dict[str, Any] = -1,
    show_arcs: bool = False,
    arc_p: float | dict[str, Any] = 0.0,
    selected_indices: list[int] | None = None,
    trap_indices: list[int] | None = None,
    dimmed_indices: list[int] | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "items": items if items is not None else _REACHABLE_ITEMS,
        "iconType": "box",
        "actorIdx": -1,
        "actorKind": "",
        "alarmPair": alarm_pair,
        "alarmP": alarm_p,
        "dpSlots": dp_slots if dp_slots is not None else [],
        "dpFilledCount": dp_filled_count,
        "activeIdx": active_idx,
        "showArcs": show_arcs,
        "arcP": arc_p,
        "selectedIndices": selected_indices or [],
        "trapIndices": trap_indices or [],
        "dimmedIndices": dimmed_indices or [],
        "x": 54,
        "y": 565,
        "width": 972,
        "height": 430,
        "enterP": 1.0,
    }
    if alarm_label:
        props["alarmLabel"] = alarm_label
    return {
        "id": "icon-street",
        "type": "icon_street",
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
    stamp_text: str = "",
    stamp_p: float | dict[str, Any] = 0.0,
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
        "stampP": stamp_p,
        "inPause": in_pause,
        "x": 64,
        "y": 1025,
        "width": 952,
        "height": 265,
        "enterP": 1.0,
    }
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
            "y": 1335,
            "width": 952,
            "height": 70,
        },
    }


EPISODE = EpisodeSpec(
    slug="coding_jump_game_demo",
    track="coding",
    title="Jump Game",
    badge="LeetCode #55 · Medium",
    has_host=False,
    host_persona=None,
    payload={
        "nums": list(REACHABLE_NUMS),
        "trapped_nums": list(TRAPPED_NUMS),
        "reachable_farthest": list(REACHABLE_FARTHEST),
        "trapped_farthest": list(TRAPPED_FARTHEST),
        "answer": OPTIMAL_ANSWER,
        "trapped_answer": TRAPPED_ANSWER,
        "jump_game_ii_min_jumps": JUMP_GAME_II_MIN_JUMPS,
        "brute_code_lines": list(_BRUTE_CODE_LINES),
        "dp_trap_code_lines": list(_DP_TRAP_CODE_LINES),
        "greedy_code_lines": list(_GREEDY_CODE_LINES),
        "trace_branch_steps": list(_TRACE_BRANCH_STEPS),
        "persistent_blocks": [],
        "cover_blocks": [
            _header_block(show_pills=False),
            _array_street_block(
                items=_REACHABLE_ITEMS,
                selected_indices=[0],
                trap_indices=[4],
            ),
            _equation_block(
                mode="counter",
                hero_value="?",
                hero_unit="can you reach the last index?",
                in_pause=False,
            ),
            _caption_block(
                "Array {gold:[2, 3, 1, 1, 4]} · can you reach the {gold:end?}"
            ),
        ],
    },
    cover={
        "hook": "nums = [2, 3, 1, 1, 4]. Can you reach the end?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Meta says if you can solve this array jump problem in linear time, "
                "you belong on their engineering team. "
                "Each value is your max jump length."
            ),
            pause_after=0.30,
            keywords={"length": "length"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="length", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        active_idx={"from": 0, "to": 4, "start": 0.4, "dur": 3.0, "round": True},
                        selected_indices=[0],
                        trap_indices=[4],
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="[2, 3, 1, 1, 4]",
                        hero_unit="max jump length per index",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Each number is your {gold:max jump length} from that index."
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="Starting at index zero, can you reach the end?",
            pause_after=1.05,
            keywords={"reach": "reach"},
            sfx=[
                SfxTrigger(kind="pop", anchor="reach", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        selected_indices=[0],
                        trap_indices=[4],
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="Can you reach the end?",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Starting at index 0, can you {gold:reach the end?}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="pause_cta",
            scene="pause_cta",
            style="explain",
            text="Pause, and find the fastest strategy.",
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
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        selected_indices=[0],
                        trap_indices=[4],
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="Can you reach the end?",
                        in_pause=True,
                    ),
                    _caption_block(
                        "Pause, and find the {gold:fastest strategy.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="trivial",
            scene="trivial",
            style="explain",
            text=(
                "Brute-force recursion tries every jump from every index. "
                "On large arrays, branches explode exponentially and time out."
            ),
            pause_after=0.45,
            keywords={"explode": "explode", "out": "out"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="stamp", anchor="out", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="1 · brute-force recursion",
                        lines=_BRUTE_CODE_LINES,
                        active_lines=[3, 4],
                        show_complexity=False,
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        active_idx={"from": 0, "to": 3, "start": 0.2, "dur": 2.4, "round": True},
                        show_arcs=True,
                        arc_p={"from": 0.0, "to": 1.0, "beat": "explode", "dur": 0.8},
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["2", "×", "2", "×", "2", "×", "..."],
                        equation_result="2ⁿ",
                        hero_value="O(2ⁿ)",
                        hero_unit="exponential branches",
                        stamp_text="TLE · FAILED",
                        stamp_p={"from": 0.0, "to": 1.0, "beat": "out", "dur": 0.35},
                        in_pause=False,
                    ),
                    _caption_block(
                        "Brute-force recursion explodes to {warn:O(2ⁿ)} and times out."
                    ),
                ],
            },
        ),
        CueSpec(
            id="dp_or_trap",
            scene="dp_or_trap",
            style="twist",
            text=(
                "Now watch the classic trap: three, two, one, zero, four. "
                "Every path hits that zero dead-end, leaving index four unreachable."
            ),
            pause_after=0.50,
            keywords={"zero": "zero", "unreachable": "unreachable"},
            sfx=[
                SfxTrigger(kind="thud", anchor="zero", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="stamp", anchor="unreachable", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="2 · the zero dead-end trap",
                        lines=_DP_TRAP_CODE_LINES,
                        active_lines=[3, 4, 5],
                        show_complexity=False,
                    ),
                    _array_street_block(
                        items=_TRAPPED_ITEMS,
                        dp_slots=TRAPPED_FARTHEST,
                        dp_filled_count={"from": 1, "to": 4, "start": 0.2, "dur": 2.0, "round": True},
                        alarm_pair=[3, 3],
                        alarm_p={"from": 0.0, "to": 1.0, "beat": "zero", "dur": 0.45},
                        alarm_label="0 DEAD-END · STUCK",
                        dimmed_indices=[4],
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["max reach", "at idx 3"],
                        equation_result="3 < 4",
                        hero_value="False",
                        hero_unit="trapped at index 3",
                        stamp_text="DEAD-END",
                        stamp_p={"from": 0.0, "to": 1.0, "beat": "unreachable", "dur": 0.35},
                        in_pause=False,
                    ),
                    _caption_block(
                        "On {warn:[3, 2, 1, 0, 4]}, every path hits the {warn:zero dead-end.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="optimal_intuition",
            scene="optimal_intuition",
            style="explain",
            text=(
                "Here is the greedy trick. Don't track paths. "
                "Track one integer, farthest, the furthest index reachable so far. "
                "If i passes farthest, return false."
            ),
            pause_after=0.45,
            keywords={"farthest": "farthest", "false": "false"},
            sfx=[
                SfxTrigger(kind="draw", anchor="farthest", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="false", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · one-pass greedy",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[2, 4, 5],
                        show_complexity=False,
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        dp_slots=REACHABLE_FARTHEST,
                        dp_filled_count={"from": 1, "to": 2, "beat": "farthest", "dur": 1.0, "round": True},
                        active_idx=1,
                        selected_indices=[0, 1],
                        show_arcs=True,
                        arc_p={"from": 0.0, "to": 1.0, "beat": "farthest", "dur": 0.8},
                    ),
                    _equation_block(
                        mode="counter",
                        beat_anchor="O(2ⁿ) brute-force to beat",
                        hero_value="farthest",
                        hero_unit="furthest index reachable so far",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Track one integer: {gold:farthest = max(farthest, i + jump).}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="code_trace",
            scene="code_trace",
            style="explain",
            text=(
                "Trace two, three, one, one, four. "
                "Index zero reaches two. "
                "Index one jumps to four, reaching the end. "
                "Every later index stays inside reach."
            ),
            pause_after=0.45,
            keywords={"zero": "zero", "four": "four", "reach": "reach"},
            sfx=[
                SfxTrigger(kind="click", anchor="zero", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="four", offset=0.0, gain_db=-9.5),
                SfxTrigger(kind="click", anchor="reach", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · one-pass greedy",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[2, 3],
                        active_line_beats=[
                            {"beat": "zero", "lines": [3, 5]},
                            {"beat": "four", "lines": [4, 5]},
                            {"beat": "reach", "lines": [6]},
                        ],
                        show_complexity=False,
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        dp_slots=REACHABLE_FARTHEST,
                        dp_filled_count={"from": 1, "to": 5, "start": 0.25, "dur": 5.0, "round": True},
                        active_idx={"from": 0, "to": 4, "start": 0.25, "dur": 5.0, "round": True},
                        selected_indices=[0, 1, 4],
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="branch",
                        beat_anchor="target: last index 4",
                        branch_steps=_TRACE_BRANCH_STEPS,
                        branch_step_idx={"from": 0, "to": 4, "start": 0.25, "dur": 5.0, "round": True},
                        left_branch="i = 4 <= farthest (4)",
                        right_branch="max(4, 4 + 4) = 8",
                        hero_value="True",
                        hero_unit="last index 4 reached",
                        in_pause=False,
                    ),
                    _caption_block(
                        "At index 1: {gold:farthest = max(2, 1 + 3) = 4.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="payoff",
            scene="payoff",
            style="twist",
            text="The loop finishes without stranding i, so we return true.",
            pause_after=0.70,
            keywords={"true": "true"},
            sfx=[
                SfxTrigger(kind="chime", anchor="true", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · one-pass greedy",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[6],
                        show_complexity=False,
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        dp_slots=REACHABLE_FARTHEST,
                        dp_filled_count=5,
                        active_idx=4,
                        selected_indices=[0, 1, 2, 3, 4],
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["farthest 4", ">=", "last 4"],
                        equation_result="True",
                        hero_value="True",
                        hero_unit="end index reachable",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Loop completes cleanly: {good:return True!}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="complexity",
            scene="complexity",
            style="explain",
            text=(
                "One pass checks each element once, "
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
                        label="3 · one-pass greedy",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[2, 3, 4, 5, 6],
                        show_complexity=True,
                        pills_beat="time",
                        time_text="TIME O(n)",
                        space_text="SPACE O(1)",
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        dp_slots=REACHABLE_FARTHEST,
                        dp_filled_count=5,
                        selected_indices=[0, 1, 2, 3, 4],
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["1 pass", "1 variable"],
                        equation_result="Optimal",
                        hero_value="O(n) / O(1)",
                        hero_unit="time and extra space",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Optimal complexity: {alt:O(n) time} and {good:O(1) space.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="outro",
            scene="outro",
            style="outro",
            text=(
                "Now what if you're guaranteed to reach the end, "
                "and Meta asks for the minimum number of jumps? "
                "Drop your algorithm below."
            ),
            pause_after=0.55,
            keywords={"minimum": "minimum", "jumps": "jumps"},
            sfx=[
                SfxTrigger(kind="pop", anchor="minimum", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="bonus · Jump Game II (min jumps)",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[1, 5, 6],
                        show_complexity=True,
                        time_text="TIME O(n)",
                        space_text="SPACE O(1)",
                    ),
                    _array_street_block(
                        items=_REACHABLE_ITEMS,
                        dp_slots=["J0", "J1", "J1", "J2", "J2"],
                        dp_filled_count={"from": 1, "to": 5, "start": 0.2, "dur": 2.4, "round": True},
                        active_idx={"from": 0, "to": 4, "start": 0.2, "dur": 2.4, "round": True},
                        selected_indices=[0, 1, 4],
                        show_arcs=True,
                        arc_p={"from": 0.0, "to": 1.0, "beat": "minimum", "dur": 1.1},
                    ),
                    _equation_block(
                        mode="branch",
                        left_branch="jump 1: window [1..2]",
                        right_branch="jump 2: window [3..4]",
                        hero_value="?",
                        hero_unit="minimum jumps to reach index 4",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Bonus: {gold:minimum jumps} to reach the end? Drop your algorithm below!",
                        badge="BONUS",
                    ),
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the Jump Game EpisodeSpec."""
    return EPISODE


def can_jump(nums: list[int]) -> bool:
    """O(n) time, O(1) space greedy reachability matching _GREEDY_CODE_LINES."""
    farthest = 0
    for i, jump in enumerate(nums):
        if i > farthest:
            return False
        farthest = max(farthest, i + jump)
    return True


def _can_jump_bfs(nums: list[int]) -> bool:
    """Independent BFS reachability oracle."""
    n = len(nums)
    if n <= 1:
        return True
    visited = {0}
    queue: deque[int] = deque([0])
    while queue:
        idx = queue.popleft()
        max_reach = min(n - 1, idx + nums[idx])
        if max_reach >= n - 1:
            return True
        for nxt in range(idx + 1, max_reach + 1):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return False


def _min_jumps_bfs(nums: list[int]) -> int:
    """Independent BFS oracle for Jump Game II minimum jumps."""
    n = len(nums)
    if n <= 1:
        return 0
    visited = {0}
    queue: deque[tuple[int, int]] = deque([(0, 0)])
    while queue:
        idx, steps = queue.popleft()
        max_reach = min(n - 1, idx + nums[idx])
        if max_reach >= n - 1:
            return steps + 1
        for nxt in range(idx + 1, max_reach + 1):
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, steps + 1))
    return -1


def _trace_farthest(nums: list[int]) -> list[int | str]:
    """Compute per-index farthest values (marking stranded indices with 'X')."""
    farthest = 0
    out: list[int | str] = []
    for i, jump in enumerate(nums):
        if i > farthest:
            out.append("X")
        else:
            farthest = max(farthest, i + jump)
            out.append(farthest)
    return out


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Jump Game greedy solver vs independent BFS oracle across 500 seeded random arrays."""
    data = payload if payload is not None else EPISODE.payload
    nums = [int(x) for x in data["nums"]]
    trapped = [int(x) for x in data["trapped_nums"]]

    assert nums == [2, 3, 1, 1, 4], f"Unexpected reachable nums: {nums}"
    assert trapped == [3, 2, 1, 0, 4], f"Unexpected trapped nums: {trapped}"

    # Verify canonical edge cases
    edge_cases: list[tuple[list[int], bool]] = [
        ([0], True),
        ([2, 3, 1, 1, 4], True),
        ([3, 2, 1, 0, 4], False),
        ([0, 1], False),
        ([1, 0, 1, 0], False),
        ([2, 0, 0], True),
    ]
    for arr, expected in edge_cases:
        got_greedy = can_jump(arr)
        got_bfs = _can_jump_bfs(arr)
        assert got_greedy == got_bfs == expected, (
            f"Edge case mismatch on {arr}: greedy={got_greedy}, bfs={got_bfs}, expected={expected}"
        )

    assert can_jump(nums) is bool(data["answer"]) is True
    assert can_jump(trapped) is bool(data["trapped_answer"]) is False
    assert _trace_farthest(nums) == list(data["reachable_farthest"])
    assert _trace_farthest(trapped) == list(data["trapped_farthest"])
    assert _min_jumps_bfs(nums) == int(data["jump_game_ii_min_jumps"]) == 2

    # 500 seeded random arrays comparing can_jump vs independent BFS oracle
    rng = random.Random(20261226)
    trials = 500
    for trial in range(trials):
        length = rng.randint(1, 20)
        # Mix zero-heavy and general jump arrays to exercise both True and False outcomes
        if trial % 2 == 0:
            arr = [rng.choices([0, 1, 2, 3], weights=[4, 3, 2, 1])[0] for _ in range(length)]
        else:
            arr = [rng.randint(0, 5) for _ in range(length)]
        got_greedy = can_jump(arr)
        got_bfs = _can_jump_bfs(arr)
        assert got_greedy == got_bfs, (
            f"Mismatch on trial {trial} ({arr}): greedy={got_greedy} != bfs={got_bfs}"
        )

    return {
        "nums": nums,
        "trapped_nums": trapped,
        "reachable_farthest": list(data["reachable_farthest"]),
        "trapped_farthest": list(data["trapped_farthest"]),
        "answer": "True",
        "trapped_answer": "False",
        "jump_game_ii_min_jumps": 2,
        "random_trials": trials,
    }
