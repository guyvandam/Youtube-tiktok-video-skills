"""Flagship Coding Episode #02: House Robber (LeetCode #198) — O(1)-Space Dynamic Programming.

Spoiler-free @algomindapp structural flow (11 cues):
  1. hook: Amazon firm-challenge hook + visual street of 8 houses ($5k..$8k),
     total $41k counter below — ZERO code card, ZERO complexity pills.
  2. alarm: Burglar steps between $6k and $9k (idx 2.5) — crimson flash +
     concentric alarm ripples + "6 + 9: alarm" + thud SFX.
  3. question: Giant '?' hero readout + real 1.05s dramatic pause.
  4. pause_cta: "Pause, and drop your number." — centered 48px radial countdown ring + 4 tick SFX (2.50s).
  5. naive: Compact 4-line Python card ("1 · every other house") fades in at top;
     odd houses [0, 2, 4, 6] glow gold; live equation 5 + 6 + 7 + 3 = 21 ("21 thousand").
  6. greedy_fail: Compact 5-line Python card ("2 · greedy biggest first");
     greedy grabs [3, 7, 0, 5] -> $9k + $8k + $5k + $2k = $24k, slammed with "GREEDY FAILS".
  7. dp_setup: Compact 8-line DP Python card ("3 · skip or rob") swaps in at top;
     DP memory slots pop in above rooftops ([5, 5, 11]); "$24k to beat" anchor.
  8. dp_walk: Live DP branchSteps synced across houses 4..8;
     dual glowing Bezier jump arcs + counter climbing to 26.
  9. payoff: Optimal houses [0, 2, 4, 7] glow gold, untouched $9k house [3] gets crisp white
     outline; 5 + 6 + 7 + 8 = 26; chime SFX + real 0.75s dramatic pause.
  10. complexity: Earned TIME O(n) / SPACE O(1) pills illuminate on the DP code card +
     real 0.95s dramatic pause before the closing bonus question.
  11. outro: Animated circular-street morph (House Robber II) landing after the 0.95s pause.
"""

from __future__ import annotations

import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

NUMS: list[int] = [5, 1, 6, 9, 7, 2, 3, 8]
DP_SLOTS: list[int] = [5, 5, 11, 14, 18, 18, 21, 26]
OPTIMAL_INDICES: list[int] = [0, 2, 4, 7]
NAIVE_ODD_INDICES: list[int] = [0, 2, 4, 6]
GREEDY_INDICES: list[int] = [3, 7, 0, 5]  # $9k + $8k + $5k + $2k = $24k
TRAP_INDICES: list[int] = [3]  # $9k house — biggest on the street, never touched!
TOTAL_STREET: int = sum(NUMS)  # 41 ($41k)
NAIVE_BEST: int = sum(NUMS[i] for i in NAIVE_ODD_INDICES)  # 21 ($21k)
GREEDY_BEST: int = sum(NUMS[i] for i in GREEDY_INDICES)  # 24 ($24k)
OPTIMAL_ANSWER: int = sum(NUMS[i] for i in OPTIMAL_INDICES)  # 26 ($26k)

_HOUSE_ITEMS: list[dict[str, Any]] = [
    {"label": f"${value}k", "value": value, "index": idx + 1}
    for idx, value in enumerate(NUMS)
]

_NAIVE_CODE_LINES: list[str] = [
    "def rob_every_other(nums):",
    "    odd  = sum(nums[0::2])",
    "    even = sum(nums[1::2])",
    "    return max(odd, even)",
]

_GREEDY_CODE_LINES: list[str] = [
    "def rob_greedy(nums):",
    "    picked = set()",
    "    for v, i in sorted([(x, i) for i, x in enumerate(nums)], reverse=True):",
    "        if i - 1 not in picked and i + 1 not in picked: picked.add(i)",
    "    return sum(nums[i] for i in picked)  # $24k",
]

_DP_CODE_LINES: list[str] = [
    "def rob(nums):",
    "    prev2, prev1 = 0, 0",
    "    for x in nums:",
    "        skip = prev1",
    "        take = prev2 + x",
    "        best = max(skip, take)",
    "        prev2, prev1 = prev1, best",
    "    return prev1",
]

_DP_BRANCH_STEPS: list[dict[str, Any]] = [
    {"leftBranch": "skip 11", "rightBranch": "rob 9 + 5 = 14", "heroValue": 14, "heroUnit": "thousand"},
    {"leftBranch": "skip 14", "rightBranch": "rob 7 + 11 = 18", "heroValue": 18, "heroUnit": "thousand"},
    {"leftBranch": "skip 18", "rightBranch": "rob 2 + 14 = 16", "heroValue": 18, "heroUnit": "thousand"},
    {"leftBranch": "skip 18", "rightBranch": "rob 3 + 18 = 21", "heroValue": 21, "heroUnit": "thousand"},
    {"leftBranch": "skip 21", "rightBranch": "rob 8 + 18 = 26", "heroValue": 26, "heroUnit": "thousand"},
]


def _header_block(*, show_pills: bool = False) -> dict[str, Any]:
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": {
            "title": "House Robber",
            "premise": "Eight houses on one street. Adjacent homes share an alarm.",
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
    show_complexity: bool = False,
    time_text: str = "TIME O(n)",
    space_text: str = "SPACE O(1)",
    enter_p: float | dict[str, Any] = 1.0,
) -> dict[str, Any]:
    return {
        "id": "compact-code",
        "type": "compact_code",
        "props": {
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
        },
    }


def _street_block(
    *,
    actor_idx: float | dict[str, Any] = 0.0,
    alarm_pair: list[int] | None = None,
    alarm_p: float | dict[str, Any] = 0.0,
    dp_slots: list[int] | None = None,
    dp_filled_count: int | float | dict[str, Any] = 0,
    active_idx: int | float | dict[str, Any] = -1,
    show_arcs: bool = False,
    arc_p: float | dict[str, Any] = 0.0,
    selected_indices: list[int] | None = None,
    trap_indices: list[int] | None = None,
    dimmed_indices: list[int] | None = None,
    circular_p: float | dict[str, Any] = 0.0,
) -> dict[str, Any]:
    return {
        "id": "icon-street",
        "type": "icon_street",
        "props": {
            "items": _HOUSE_ITEMS,
            "iconType": "house",
            "actorIdx": actor_idx,
            "actorKind": "burglar",
            "alarmPair": alarm_pair,
            "alarmP": alarm_p,
            "dpSlots": dp_slots if dp_slots is not None else DP_SLOTS,
            "dpFilledCount": dp_filled_count,
            "activeIdx": active_idx,
            "showArcs": show_arcs,
            "arcP": arc_p,
            "selectedIndices": selected_indices or [],
            "trapIndices": trap_indices or [],
            "dimmedIndices": dimmed_indices or [],
            "circularP": circular_p,
            "x": 54,
            "y": 565,
            "width": 972,
            "height": 430,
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
    slug="coding_house_robber_demo",
    track="coding",
    title="House Robber",
    badge="LeetCode #198 · Medium",
    has_host=False,
    host_persona=None,
    payload={
        "nums": list(NUMS),
        "total_street": TOTAL_STREET,
        "naive_odd_indices": list(NAIVE_ODD_INDICES),
        "naive_best": NAIVE_BEST,
        "greedy_indices": list(GREEDY_INDICES),
        "greedy_best": GREEDY_BEST,
        "dp_slots": list(DP_SLOTS),
        "optimal_indices": list(OPTIMAL_INDICES),
        "trap_indices": list(TRAP_INDICES),
        "answer": OPTIMAL_ANSWER,
        "naive_code_lines": list(_NAIVE_CODE_LINES),
        "greedy_code_lines": list(_GREEDY_CODE_LINES),
        "dp_code_lines": list(_DP_CODE_LINES),
        "persistent_blocks": [],
        "cover_blocks": [
            _header_block(show_pills=False),
            _street_block(
                actor_idx=2.5,
                alarm_pair=[2, 3],
                alarm_p=0.65,
            ),
            _equation_block(
                mode="counter",
                hero_value="?",
                hero_unit="thousand",
                in_pause=False,
            ),
            _caption_block(
                "What is the most you can steal without an {warn:alarm?}"
            ),
        ],
    },
    cover={
        "hook": "8 houses. Adjacent alarms. Most you can steal?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Amazon says that if you can't solve this House Robber problem, "
                "you don't have a place with us. "
                "Eight houses hold forty-one thousand dollars in cash."
            ),
            pause_after=0.30,
            keywords={"cash": "cash"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="cash", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _street_block(
                        actor_idx={"from": 0.0, "to": 2.0, "start": 0.25, "dur": 4.2},
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value=f"${TOTAL_STREET}k",
                        hero_unit="total on the street",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Eight houses hold {gold:$41k} in cash along one street."
                    ),
                ],
            },
        ),
        CueSpec(
            id="alarm",
            scene="alarm",
            style="explain",
            text=(
                "Rob two adjacent houses, and the silent alarm fires."
            ),
            pause_after=0.40,
            keywords={"alarm": "alarm"},
            sfx=[
                SfxTrigger(kind="thud", anchor="alarm", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _street_block(
                        actor_idx=2.5,
                        alarm_pair=[2, 3],
                        alarm_p={"from": 0.0, "to": 1.0, "start": 0.25, "dur": 2.1},
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="6 + 9",
                        hero_unit="adjacent homes trigger the alarm",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Hit two {warn:adjacent houses} and the silent alarm fires."
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="What is the most you can steal, without triggering a single alarm?",
            pause_after=1.05,
            keywords={"most": "most"},
            sfx=[
                SfxTrigger(kind="pop", anchor="most", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _street_block(
                        actor_idx=0.0,
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="thousand",
                        in_pause=False,
                    ),
                    _caption_block(
                        "What is the {gold:most} you can steal with zero alarms?"
                    ),
                ],
            },
        ),
        CueSpec(
            id="pause_cta",
            scene="pause_cta",
            style="explain",
            text="Pause, and drop your number.",
            pause_after=2.50,
            sfx=[
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.20, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.85, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=1.50, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=2.15, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _street_block(
                        actor_idx=0.0,
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="thousand",
                        in_pause=True,
                    ),
                    _caption_block(
                        "Pause, and drop your {gold:number.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="naive",
            scene="naive",
            style="explain",
            text=(
                "Taking every other house gives twenty-one thousand, our first number to beat."
            ),
            pause_after=0.40,
            keywords={"beat": "beat"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="click", anchor="beat", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="1 · every other house",
                        lines=_NAIVE_CODE_LINES,
                        active_lines=[2, 4],
                        show_complexity=False,
                    ),
                    _street_block(
                        actor_idx={"from": 0.0, "to": 6.0, "start": 0.25, "dur": 3.4},
                        selected_indices=NAIVE_ODD_INDICES,
                        dimmed_indices=[1, 3, 5, 7],
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["5", "+", "6", "+", "7", "+", "3"],
                        equation_result="21",
                        hero_value="21",
                        hero_unit="thousand",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Every other house pays {gold:$21k}, our first score to beat."
                    ),
                ],
            },
        ),
        CueSpec(
            id="greedy_fail",
            scene="greedy_fail",
            style="explain",
            text=(
                "Going greedy grabs nine, eight, five, and two for twenty-four thousand. "
                "Greedy fails."
            ),
            pause_after=0.45,
            keywords={"fails": "fails"},
            sfx=[
                SfxTrigger(kind="thud", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="stamp", anchor="fails", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="2 · greedy biggest first",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[3, 4, 5],
                        show_complexity=False,
                    ),
                    _street_block(
                        actor_idx=3.0,
                        selected_indices=GREEDY_INDICES,
                        dimmed_indices=[1, 2, 4, 6],
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["9", "+", "8", "+", "5", "+", "2"],
                        equation_result="24",
                        hero_value="24",
                        hero_unit="thousand",
                        stamp_text="GREEDY FAILS",
                        stamp_p={"from": 0.0, "to": 1.0, "beat": "fails", "dur": 0.35},
                        in_pause=False,
                    ),
                    _caption_block(
                        "Greedy grabs {warn:$9k + $8k + $5k + $2k = $24k.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="dp_setup",
            scene="dp_setup",
            style="explain",
            text=(
                "Instead, walk left to right. "
                "At every house, either skip it, or rob it plus two doors back."
            ),
            pause_after=0.40,
            keywords={"skip": "skip", "rob": "rob"},
            sfx=[
                SfxTrigger(kind="draw", anchor="skip", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="rob", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · skip or rob",
                        lines=_DP_CODE_LINES,
                        active_lines=[2, 4, 5, 6],
                        show_complexity=False,
                    ),
                    _street_block(
                        actor_idx={"from": 0.0, "to": 2.0, "start": 0.35, "dur": 3.0},
                        dp_slots=DP_SLOTS,
                        dp_filled_count={"from": 0, "to": 3, "start": 0.35, "dur": 3.0, "round": True},
                        active_idx=2,
                        show_arcs=True,
                        arc_p={"from": 0.0, "to": 1.0, "start": 2.10, "dur": 1.0},
                    ),
                    _equation_block(
                        mode="branch",
                        left_branch="skip 5",
                        right_branch="rob 6 + 5 = 11",
                        hero_value="11",
                        hero_unit="thousand",
                        beat_anchor="$24k to beat",
                        in_pause=False,
                    ),
                    _caption_block(
                        "At every door: {alt:skip it}, or {gold:rob it} plus two back."
                    ),
                ],
            },
        ),
        CueSpec(
            id="dp_walk",
            scene="dp_walk",
            style="explain",
            text=(
                "At nine thousand, robbing beats eleven with fourteen. "
                "Rolling just two variables forward climbs cleanly to twenty-six thousand."
            ),
            pause_after=0.45,
            keywords={"fourteen": "fourteen", "twenty-six": "twenty-six"},
            sfx=[
                SfxTrigger(kind="click", anchor="fourteen", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="twenty-six", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · skip or rob",
                        lines=_DP_CODE_LINES,
                        active_lines=[4, 5, 6, 7],
                        show_complexity=False,
                    ),
                    _street_block(
                        actor_idx={"from": 3.0, "to": 7.0, "start": 0.30, "dur": 5.5},
                        dp_slots=DP_SLOTS,
                        dp_filled_count={"from": 3, "to": 8, "start": 0.30, "dur": 5.5, "round": True},
                        active_idx={"from": 3, "to": 7, "start": 0.30, "dur": 5.5, "round": True},
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="branch",
                        branch_steps=_DP_BRANCH_STEPS,
                        branch_step_idx={"from": 0, "to": 4, "start": 0.30, "dur": 5.5, "round": True},
                        left_branch="skip 21",
                        right_branch="rob 8 + 18 = 26",
                        hero_value=26,
                        hero_unit="thousand",
                        beat_anchor="$24k to beat",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Rolling {alt:prev2} and {gold:prev1} climbs straight to {gold:$26k.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="payoff",
            scene="payoff",
            style="twist",
            text=(
                "Houses one, three, five, and eight pay twenty-six thousand dollars. "
                "The nine-thousand-dollar house is never even touched!"
            ),
            pause_after=0.75,
            keywords={"twenty-six": "twenty-six", "touched": "touched"},
            sfx=[
                SfxTrigger(kind="chime", anchor="twenty-six", offset=0.0, gain_db=-8.5),
                SfxTrigger(kind="stamp", anchor="touched", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · skip or rob",
                        lines=_DP_CODE_LINES,
                        active_lines=[8],
                        show_complexity=False,
                    ),
                    _street_block(
                        actor_idx=7.0,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=8,
                        selected_indices=OPTIMAL_INDICES,
                        trap_indices=TRAP_INDICES,
                        dimmed_indices=[1, 5, 6],
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["5", "+", "6", "+", "7", "+", "8"],
                        equation_result="26",
                        hero_value="26",
                        hero_unit="thousand",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Optimal loot is {gold:$26k}, and the {warn:$9k} house is untouched!"
                    ),
                ],
            },
        ),
        CueSpec(
            id="complexity",
            scene="complexity",
            style="explain",
            text="One single pass. Linear O of n time, and constant O of one extra space.",
            pause_after=0.95,
            keywords={"pass": "pass", "space": "space"},
            sfx=[
                SfxTrigger(kind="pop", anchor="pass", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="space", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · skip or rob",
                        lines=_DP_CODE_LINES,
                        active_lines=[2, 3, 7, 8],
                        show_complexity=True,
                        time_text="TIME O(n)",
                        space_text="SPACE O(1)",
                    ),
                    _street_block(
                        actor_idx=7.0,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=8,
                        selected_indices=OPTIMAL_INDICES,
                        trap_indices=TRAP_INDICES,
                        dimmed_indices=[1, 5, 6],
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["5", "+", "6", "+", "7", "+", "8"],
                        equation_result="26",
                        hero_value="26",
                        hero_unit="thousand",
                        in_pause=False,
                    ),
                    _caption_block(
                        "One pass: {alt:O(n) time} and {gold:O(1) extra space.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="outro",
            scene="outro",
            style="outro",
            text=(
                "Now, what if the street is a circle, where house one connects to house eight? "
                "Follow, and comment your trick."
            ),
            pause_after=0.60,
            keywords={"circle": "circle"},
            sfx=[
                SfxTrigger(kind="pop", anchor="circle", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · skip or rob",
                        lines=_DP_CODE_LINES,
                        active_lines=[1, 8],
                        show_complexity=True,
                        time_text="TIME O(n)",
                        space_text="SPACE O(1)",
                    ),
                    _street_block(
                        actor_idx=0.0,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=8,
                        selected_indices=OPTIMAL_INDICES,
                        trap_indices=TRAP_INDICES,
                        dimmed_indices=[1, 5, 6],
                        circular_p={"from": 0.0, "to": 1.0, "start": 0.15, "dur": 1.3},
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="circular street · #1 ↔ #8",
                        in_pause=False,
                    ),
                    _caption_block(
                        "What if the street is a {gold:circle?} Comment your trick!",
                        badge="BONUS",
                    ),
                ],
            },
        ),
    ],
)


def _rob_dp_o1(nums: list[int]) -> int:
    """Reference O(1)-space dynamic programming solution matching _DP_CODE_LINES."""
    prev2, prev1 = 0, 0
    for x in nums:
        skip = prev1
        take = prev2 + x
        best = max(skip, take)
        prev2, prev1 = prev1, best
    return prev1


def _rob_dp_table(nums: list[int]) -> list[int]:
    """Return running DP prefix maxima for each house."""
    prev2, prev1 = 0, 0
    table: list[int] = []
    for x in nums:
        best = max(prev1, prev2 + x)
        table.append(best)
        prev2, prev1 = prev1, best
    return table


def _rob_bruteforce(nums: list[int]) -> tuple[int, list[list[int]]]:
    """Exhaustive non-adjacent subset search returning (best_loot, all_optimal_subsets)."""
    n = len(nums)
    best_val = 0
    best_subsets: list[list[int]] = [[]]
    for mask in range(1 << n):
        if mask & (mask << 1):
            continue
        subset = [i for i in range(n) if (mask >> i) & 1]
        val = sum(nums[i] for i in subset)
        if val > best_val:
            best_val = val
            best_subsets = [subset]
        elif val == best_val:
            best_subsets.append(subset)
    return best_val, best_subsets


def verify_house_robber(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify House Robber O(1)-space DP vs exhaustive brute force across 500 random arrays
    plus exact episode payload invariants for [5, 1, 6, 9, 7, 2, 3, 8] -> 26.
    """
    data = payload if payload is not None else EPISODE.payload
    nums = [int(x) for x in data["nums"]]
    assert nums == [5, 1, 6, 9, 7, 2, 3, 8], f"Unexpected nums: {nums}"

    total_street = sum(nums)
    assert total_street == int(data["total_street"]) == 41, (
        f"Total street mismatch: sum={total_street}, payload={data['total_street']}"
    )

    naive_odd = sum(nums[0::2])
    naive_even = sum(nums[1::2])
    naive_best = max(naive_odd, naive_even)
    assert naive_odd == 21 and naive_even == 20 and naive_best == int(data["naive_best"]) == 21

    dp_table = _rob_dp_table(nums)
    assert dp_table == [5, 5, 11, 14, 18, 18, 21, 26], f"DP table mismatch: {dp_table}"
    assert dp_table == list(data["dp_slots"]), f"Payload dp_slots mismatch: {data['dp_slots']}"

    dp_ans = _rob_dp_o1(nums)
    bf_ans, bf_subsets = _rob_bruteforce(nums)
    assert dp_ans == bf_ans == 26 == int(data["answer"]), (
        f"Optimal answer mismatch: dp={dp_ans}, bf={bf_ans}, payload={data['answer']}"
    )
    assert bf_subsets == [[0, 2, 4, 7]], f"Expected unique optimal subset [0, 2, 4, 7], got {bf_subsets}"
    assert list(data["optimal_indices"]) == [0, 2, 4, 7]
    assert 3 not in bf_subsets[0], "The $9k house (index 3) must remain untouched!"

    # 500 seeded random arrays comparing O(1)-space DP against exhaustive brute force
    rng = random.Random(20261221)
    trials = 500
    for _ in range(trials):
        length = rng.randint(0, 14)
        arr = [rng.randint(0, 50) for _ in range(length)]
        got_dp = _rob_dp_o1(arr)
        got_bf, _ = _rob_bruteforce(arr)
        assert got_dp == got_bf, f"DP != brute-force on {arr}: {got_dp} != {got_bf}"

    return {
        "nums": nums,
        "total_street": total_street,
        "naive_odd": naive_odd,
        "naive_even": naive_even,
        "naive_best": naive_best,
        "dp_slots": dp_table,
        "answer": dp_ans,
        "optimal_indices": bf_subsets[0],
        "untouched_max_house_idx": 3,
        "random_trials": trials,
    }
