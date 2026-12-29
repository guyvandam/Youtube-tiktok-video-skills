"""Flagship Coding Episode #03: Coin Change (LeetCode #322) — Bottom-Up Dynamic Programming.

Spoiler-free @algomindapp structural flow (10 cues):
  1. hook: Google firm-challenge hook + coins [1, 3, 4], target 6 — ZERO code card, ZERO complexity pills.
  2. question: Giant '?' hero readout + real 1.05s dramatic pause (inPause=False).
  3. pause_cta: "Pause, and drop your number." — centered 48px radial countdown ring + 4 tick SFX (2.50s).
  4. trivial: Compact 3-line Python card ("1 · all ones"); 1 + 1 + 1 + 1 + 1 + 1 = 6 ("6 coins to beat").
  5. greedy_fail: Compact 5-line Python card ("2 · greedy largest first"); 4 + 1 + 1 = 6 (3 coins),
     slammed with crimson "GREEDY FAILS" stamp + stamp SFX.
  6. dp_setup: Compact 7-line bottom-up DP Python card ("3 · dynamic programming");
     DP table fills 0..3 ([0, 1, 2, 1]) with "3 coins to beat" anchor.
  7. dp_walk: Live DP arcs + synced branchSteps for amounts 4, 5, 6, ending at
     "use 4: 1 + dp[2] = 3" vs "use 3: 1 + dp[3] = 2" -> heroValue 2.
  8. payoff: Optimal 3 + 3 = 6 (2 coins) + chime SFX + real 0.70s pause before complexity.
  9. complexity: Earned TIME O(n·k) / SPACE O(n) pills illuminate + real 0.90s pause before outro.
  10. outro: Animated Coin Change II bonusWaysMode branching all distinct combinations into 6 (? WAYS).
"""

from __future__ import annotations

from collections import deque
import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

COINS: list[int] = [1, 3, 4]
TARGET: int = 6
DP_SLOTS: list[int] = [0, 1, 2, 1, 1, 2, 2]
TRIVIAL_PATH: list[int] = [1, 1, 1, 1, 1, 1]
GREEDY_PATH: list[int] = [4, 1, 1]
OPTIMAL_PATH: list[int] = [3, 3]
OPTIMAL_ANSWER: int = len(OPTIMAL_PATH)  # 2 coins

_TRIVIAL_CODE_LINES: list[str] = [
    "def all_ones(target):",
    "    return [1] * target",
    "    # 6 coins to beat",
]

_GREEDY_CODE_LINES: list[str] = [
    "def greedy(coins, target):",
    "    used = []",
    "    for c in sorted(coins, reverse=True):",
    "        while target >= c: target -= c; used.append(c)",
    "    return used  # [4, 1, 1] -> 3 coins",
]

_DP_CODE_LINES: list[str] = [
    "def coin_change(coins, target):",
    "    dp = [target + 1] * (target + 1)",
    "    dp[0] = 0",
    "    for amt in range(1, target + 1):",
    "        for c in coins:",
    "            if c <= amt: dp[amt] = min(dp[amt], 1 + dp[amt - c])",
    "    return dp[target]",
]

_DP_BRANCH_STEPS: list[dict[str, Any]] = [
    {
        "leftBranch": "use 3: 1 + dp[1] = 2",
        "rightBranch": "use 4: 1 + dp[0] = 1",
        "heroValue": 1,
        "heroUnit": "coin for amount 4",
    },
    {
        "leftBranch": "use 3: 1 + dp[2] = 3",
        "rightBranch": "use 4: 1 + dp[1] = 2",
        "heroValue": 2,
        "heroUnit": "coins for amount 5",
    },
    {
        "leftBranch": "use 4: 1 + dp[2] = 3",
        "rightBranch": "use 3: 1 + dp[3] = 2",
        "heroValue": 2,
        "heroUnit": "coins for amount 6",
    },
]


def _header_block(*, show_pills: bool = False) -> dict[str, Any]:
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": {
            "title": "Coin Change",
            "premise": "Unlimited coins [1, 3, 4]. Reach target 6 with the fewest coins.",
            "timeText": "O(n·k)",
            "spaceText": "O(n)",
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
    time_text: str = "TIME O(n·k)",
    space_text: str = "SPACE O(n)",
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


def _coin_sim_block(
    *,
    active_coins: list[int] | None = None,
    dp_slots: list[int] | None = None,
    dp_filled_count: int | float | dict[str, Any] = 0,
    active_amount: int | float | dict[str, Any] = -1,
    show_arcs: bool = False,
    arc_p: float | dict[str, Any] = 0.0,
    greedy_path: list[int] | None = None,
    show_greedy_fail: bool = False,
    stamp_p: float | dict[str, Any] = 0.0,
    bonus_ways_mode: bool = False,
    bonus_p: float | dict[str, Any] = 0.0,
) -> dict[str, Any]:
    return {
        "id": "coin-dp-sim",
        "type": "coin_dp_sim",
        "props": {
            "coins": list(COINS),
            "target": TARGET,
            "activeCoins": active_coins if active_coins is not None else [],
            "dpSlots": dp_slots if dp_slots is not None else [],
            "dpFilledCount": dp_filled_count,
            "activeAmount": active_amount,
            "showArcs": show_arcs,
            "arcP": arc_p,
            "greedyPath": greedy_path if greedy_path is not None else [],
            "showGreedyFail": show_greedy_fail,
            "stampP": stamp_p,
            "bonusWaysMode": bonus_ways_mode,
            "bonusP": bonus_p,
            "x": 54,
            "y": 545,
            "width": 972,
            "height": 455,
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
    slug="coding_coin_change_demo",
    track="coding",
    title="Coin Change",
    badge="LeetCode #322 · Medium",
    has_host=False,
    host_persona=None,
    payload={
        "coins": list(COINS),
        "target": TARGET,
        "dp_slots": list(DP_SLOTS),
        "trivial_path": list(TRIVIAL_PATH),
        "greedy_path": list(GREEDY_PATH),
        "optimal_path": list(OPTIMAL_PATH),
        "answer": OPTIMAL_ANSWER,
        "trivial_code_lines": list(_TRIVIAL_CODE_LINES),
        "greedy_code_lines": list(_GREEDY_CODE_LINES),
        "dp_code_lines": list(_DP_CODE_LINES),
        "persistent_blocks": [],
        "cover_blocks": [
            _header_block(show_pills=False),
            _coin_sim_block(
                active_coins=COINS,
                dp_slots=DP_SLOTS,
                dp_filled_count=0,
            ),
            _equation_block(
                mode="counter",
                hero_value="?",
                hero_unit="fewest coins to make 6",
                in_pause=False,
            ),
            _caption_block(
                "Coins {gold:[1, 3, 4]} · fewest coins to make {gold:6?}"
            ),
        ],
    },
    cover={
        "hook": "Coins [1, 3, 4]. Target 6. Fewest coins?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Google says that if you can't solve this Coin Change problem, "
                "you don't have a place with us. "
                "You have unlimited coins worth one, three, and four, to reach six."
            ),
            pause_after=0.30,
            keywords={"six": "six"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="six", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _coin_sim_block(
                        active_coins=COINS,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=0,
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="6",
                        hero_unit="target amount",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Unlimited coins {gold:1, 3, 4} to reach target {gold:6.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="What is the fewest number of coins that sum to six?",
            pause_after=1.05,
            keywords={"fewest": "fewest"},
            sfx=[
                SfxTrigger(kind="pop", anchor="fewest", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _coin_sim_block(
                        active_coins=COINS,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=0,
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="fewest coins",
                        in_pause=False,
                    ),
                    _caption_block(
                        "What is the {gold:fewest} number of coins that sum to 6?"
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
                    _coin_sim_block(
                        active_coins=COINS,
                        dp_slots=DP_SLOTS,
                        dp_filled_count=0,
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="fewest coins",
                        in_pause=True,
                    ),
                    _caption_block(
                        "Pause, and drop your {gold:number.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="trivial",
            scene="trivial",
            style="explain",
            text=(
                "The simplest play uses only ones. "
                "Six ones reach six, our score to beat."
            ),
            pause_after=0.45,
            keywords={"beat": "beat"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="click", anchor="beat", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="1 · all ones",
                        lines=_TRIVIAL_CODE_LINES,
                        active_lines=[2],
                        show_complexity=False,
                    ),
                    _coin_sim_block(
                        active_coins=[1],
                        dp_slots=[0, 1, 2, 3, 4, 5, 6],
                        dp_filled_count={"from": 1, "to": 7, "start": 0.2, "dur": 2.4, "round": True},
                        active_amount={"from": 1, "to": 6, "start": 0.2, "dur": 2.4, "round": True},
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["1", "+", "1", "+", "1", "+", "1", "+", "1", "+", "1"],
                        equation_result="6",
                        hero_value="6",
                        hero_unit="coins to beat",
                        in_pause=False,
                    ),
                    _caption_block(
                        "All ones take {gold:6 coins} to reach 6."
                    ),
                ],
            },
        ),
        CueSpec(
            id="greedy_fail",
            scene="greedy_fail",
            style="explain",
            text=(
                "Most candidates go greedy, picking the biggest coin first. "
                "Four, one, and one takes three coins. Greedy fails."
            ),
            pause_after=0.50,
            keywords={"fails": "fails"},
            sfx=[
                SfxTrigger(kind="thud", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="stamp", anchor="fails", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="2 · greedy largest first",
                        lines=_GREEDY_CODE_LINES,
                        active_lines=[3, 4, 5],
                        show_complexity=False,
                    ),
                    _coin_sim_block(
                        active_coins=[4, 1],
                        greedy_path=GREEDY_PATH,
                        show_greedy_fail=True,
                        stamp_p={"from": 0.0, "to": 1.0, "beat": "fails", "dur": 0.35},
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["4", "+", "1", "+", "1"],
                        equation_result="6",
                        hero_value="3",
                        hero_unit="coins",
                        stamp_text="GREEDY FAILS",
                        stamp_p={"from": 0.0, "to": 1.0, "beat": "fails", "dur": 0.35},
                        in_pause=False,
                    ),
                    _caption_block(
                        "Greedy picks {warn:4 + 1 + 1 = 6} in 3 coins."
                    ),
                ],
            },
        ),
        CueSpec(
            id="dp_setup",
            scene="dp_setup",
            style="explain",
            text=(
                "Instead, use dynamic programming. "
                "Build a table from zero to six, storing the fewest coins per amount."
            ),
            pause_after=0.45,
            keywords={"table": "table", "amount": "amount"},
            sfx=[
                SfxTrigger(kind="draw", anchor="table", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="amount", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · dynamic programming",
                        lines=_DP_CODE_LINES,
                        active_lines=[2, 3, 4],
                        show_complexity=False,
                    ),
                    _coin_sim_block(
                        active_coins=[1, 3],
                        dp_slots=DP_SLOTS,
                        dp_filled_count={"from": 1, "to": 4, "start": 0.2, "dur": 2.5, "round": True},
                        active_amount=3,
                        show_arcs=True,
                        arc_p={"from": 0.0, "to": 1.0, "start": 1.8, "dur": 0.9},
                    ),
                    _equation_block(
                        mode="counter",
                        beat_anchor="3 coins to beat",
                        hero_value="dp[0..3]",
                        hero_unit="fewest coins for each sub-amount",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Fill {alt:dp[0..6]} bottom up with the fewest coins."
                    ),
                ],
            },
        ),
        CueSpec(
            id="dp_walk",
            scene="dp_walk",
            style="explain",
            text=(
                "Amount four takes one coin. Amount five takes two. "
                "At six, using four leaves two, giving three coins. "
                "Using three leaves three, giving just two coins."
            ),
            pause_after=0.45,
            keywords={"five": "five", "two": "two"},
            sfx=[
                SfxTrigger(kind="click", anchor="five", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="two", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · dynamic programming",
                        lines=_DP_CODE_LINES,
                        active_lines=[4, 5, 6],
                        show_complexity=False,
                    ),
                    _coin_sim_block(
                        active_coins=COINS,
                        dp_slots=DP_SLOTS,
                        dp_filled_count={"from": 4, "to": 7, "start": 0.25, "dur": 5.8, "round": True},
                        active_amount={"from": 4, "to": 6, "start": 0.25, "dur": 5.8, "round": True},
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="branch",
                        beat_anchor="3 coins to beat",
                        branch_steps=_DP_BRANCH_STEPS,
                        branch_step_idx={"from": 0, "to": 2, "start": 0.25, "dur": 5.8, "round": True},
                        left_branch="use 4: 1 + dp[2] = 3",
                        right_branch="use 3: 1 + dp[3] = 2",
                        hero_value=2,
                        hero_unit="coins for amount 6",
                        in_pause=False,
                    ),
                    _caption_block(
                        "At 6: {alt:1 + dp[2] = 3} vs {gold:1 + dp[3] = 2.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="payoff",
            scene="payoff",
            style="twist",
            text=(
                "Three plus three equals six, in just two coins. "
                "Dynamic programming beats greedy cleanly."
            ),
            pause_after=0.70,
            keywords={"two": "two"},
            sfx=[
                SfxTrigger(kind="chime", anchor="two", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · dynamic programming",
                        lines=_DP_CODE_LINES,
                        active_lines=[7],
                        show_complexity=False,
                    ),
                    _coin_sim_block(
                        active_coins=[3],
                        dp_slots=DP_SLOTS,
                        dp_filled_count=7,
                        active_amount=6,
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["3", "+", "3"],
                        equation_result="6",
                        hero_value="2",
                        hero_unit="coins",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Optimal answer: {gold:3 + 3 = 6} in just {gold:2 coins!}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="complexity",
            scene="complexity",
            style="explain",
            text=(
                "Each amount checks every coin. "
                "That gives O of n times k time, and O of n space."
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
                        label="3 · dynamic programming",
                        lines=_DP_CODE_LINES,
                        active_lines=[2, 4, 5, 6, 7],
                        show_complexity=True,
                        time_text="TIME O(n·k)",
                        space_text="SPACE O(n)",
                    ),
                    _coin_sim_block(
                        active_coins=[3],
                        dp_slots=DP_SLOTS,
                        dp_filled_count=7,
                        active_amount=6,
                        show_arcs=True,
                        arc_p=1.0,
                    ),
                    _equation_block(
                        mode="equation",
                        equation_tokens=["3", "+", "3"],
                        equation_result="6",
                        hero_value="2",
                        hero_unit="coins",
                        in_pause=False,
                    ),
                    _caption_block(
                        "Complexity: {alt:O(n·k) time} and {gold:O(n) space.}"
                    ),
                ],
            },
        ),
        CueSpec(
            id="outro",
            scene="outro",
            style="outro",
            text=(
                "Now, what if we want the total number of distinct ways to make six, "
                "instead of the fewest coins? Comment your recurrence."
            ),
            pause_after=0.55,
            keywords={"ways": "ways"},
            sfx=[
                SfxTrigger(kind="pop", anchor="ways", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _compact_code_block(
                        label="3 · dynamic programming",
                        lines=_DP_CODE_LINES,
                        active_lines=[1, 6, 7],
                        show_complexity=True,
                        time_text="TIME O(n·k)",
                        space_text="SPACE O(n)",
                    ),
                    _coin_sim_block(
                        active_coins=COINS,
                        bonus_ways_mode=True,
                        bonus_p={"from": 0.0, "to": 1.0, "start": 0.2, "dur": 1.3},
                    ),
                    _equation_block(
                        mode="counter",
                        hero_value="?",
                        hero_unit="distinct ways to make 6",
                        in_pause=False,
                    ),
                    _caption_block(
                        "How many {gold:distinct ways} to make 6? Comment your recurrence!",
                        badge="BONUS",
                    ),
                ],
            },
        ),
    ],
)


def _coin_change_dp_table(coins: list[int], target: int) -> list[int]:
    """Bottom-up DP table matching _DP_CODE_LINES."""
    inf = target + 1
    dp = [inf] * (target + 1)
    dp[0] = 0
    for amt in range(1, target + 1):
        for c in coins:
            if c <= amt:
                cand = 1 + dp[amt - c]
                if cand < dp[amt]:
                    dp[amt] = cand
    return dp


def _coin_change_dp(coins: list[int], target: int) -> int:
    dp = _coin_change_dp_table(coins, target)
    return -1 if dp[target] > target else dp[target]


def _coin_change_bfs(coins: list[int], target: int) -> int:
    """Independent BFS shortest-path oracle for minimum coin count."""
    if target == 0:
        return 0
    visited = {0}
    queue: deque[tuple[int, int]] = deque([(0, 0)])
    while queue:
        amt, steps = queue.popleft()
        for c in coins:
            nxt = amt + c
            if nxt == target:
                return steps + 1
            if nxt < target and nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, steps + 1))
    return -1


def _coin_change_greedy(coins: list[int], target: int) -> list[int]:
    """Largest-coin-first greedy strategy."""
    rem = target
    used: list[int] = []
    for c in sorted(coins, reverse=True):
        while rem >= c:
            rem -= c
            used.append(c)
    return used if rem == 0 else []


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Coin Change DP vs BFS across 200 random cases and exact greedy-trap invariants."""
    data = payload if payload is not None else EPISODE.payload
    coins = [int(c) for c in data["coins"]]
    target = int(data["target"])
    assert coins == [1, 3, 4] and target == 6, f"Unexpected coins/target: {coins}, {target}"

    greedy_path = _coin_change_greedy(coins, target)
    assert greedy_path == [4, 1, 1] and sum(greedy_path) == target, f"Greedy mismatch: {greedy_path}"
    assert greedy_path == list(data["greedy_path"])

    dp_table = _coin_change_dp_table(coins, target)
    assert dp_table == [0, 1, 2, 1, 1, 2, 2], f"DP table mismatch: {dp_table}"
    assert dp_table == list(data["dp_slots"])

    dp_ans = _coin_change_dp(coins, target)
    bfs_ans = _coin_change_bfs(coins, target)
    assert dp_ans == bfs_ans == 2 == int(data["answer"]), (
        f"Optimal mismatch: dp={dp_ans}, bfs={bfs_ans}, payload={data['answer']}"
    )
    assert len(greedy_path) == 3 > dp_ans, "Greedy must strictly lose to optimal DP on [1, 3, 4], 6"
    assert sum(data["optimal_path"]) == target and len(data["optimal_path"]) == dp_ans

    rng = random.Random(20261225)
    trials = 200
    for _ in range(trials):
        k = rng.randint(2, 5)
        rand_coins = sorted(rng.sample(range(1, 15), k))
        rand_target = rng.randint(0, 45)
        got_dp = _coin_change_dp(rand_coins, rand_target)
        got_bfs = _coin_change_bfs(rand_coins, rand_target)
        assert got_dp == got_bfs, (
            f"DP != BFS on coins={rand_coins}, target={rand_target}: {got_dp} != {got_bfs}"
        )

    return {
        "coins": coins,
        "target": target,
        "greedy_path": greedy_path,
        "greedy_count": len(greedy_path),
        "dp_slots": dp_table,
        "optimal_path": list(data["optimal_path"]),
        "answer": f"{dp_ans} coins",
        "random_trials": trials,
    }
