"""Flagship Quant Episode #02: The 100 Lightbulbs Puzzle."""

from __future__ import annotations

import math
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger


def _simulate_passes(n_bulbs: int, max_person: int) -> list[int]:
    """Return sorted 1-indexed bulb numbers that remain ON after passes 1..max_person."""
    state = [False] * (n_bulbs + 1)
    for person in range(1, max_person + 1):
        for bulb in range(person, n_bulbs + 1, person):
            state[bulb] = not state[bulb]
    return [i for i in range(1, n_bulbs + 1) if state[i]]


_PASS_1_LIT: list[int] = _simulate_passes(100, 1)
_PASS_2_LIT: list[int] = _simulate_passes(100, 2)
_PASS_3_LIT: list[int] = _simulate_passes(100, 3)
_FINAL_SQUARES: list[int] = _simulate_passes(100, 100)
_DIVISORS_12: list[int] = [1, 2, 3, 4, 6, 12]
_OPTIONS: list[str] = ["10 bulbs", "25 bulbs", "50 bulbs"]


def _quant_header(subtitle: str = "") -> dict[str, Any]:
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": {
            "label": "Quant interview",
            "number": "#02",
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _bulb_grid(
    *,
    lit_cells: list[int],
    highlight_cells: list[int] | None = None,
    label: str = "",
    zoom_out_p: float | dict[str, Any] | None = None,
    target_rows: int = 25,
    target_cols: int = 40,
    zoom_badge: str | None = None,
    y: int = 345,
    height: int = 610,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "rows": 10,
        "cols": 10,
        "litCells": list(lit_cells),
        "highlightCells": list(highlight_cells or []),
        "label": label,
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if zoom_out_p is not None:
        props["zoomOutP"] = zoom_out_p
        props["targetRows"] = target_rows
        props["targetCols"] = target_cols
        if zoom_badge is not None:
            props["zoomBadge"] = zoom_badge
    return {
        "id": "bulbs-grid",
        "type": "grid_toggle",
        "props": props,
    }


def verify_100_bulbs(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify the 100 Lightbulbs puzzle by exact simulation of all 100 toggle passes."""
    n_bulbs = int(payload.get("n_bulbs", 100)) if payload else 100
    assert n_bulbs == 100, f"Expected 100 bulbs, got {n_bulbs}"

    # Exact simulation of 100 people toggling multiples of 1..100
    bulbs = [False] * (n_bulbs + 1)
    for person in range(1, n_bulbs + 1):
        for idx in range(person, n_bulbs + 1, person):
            bulbs[idx] = not bulbs[idx]
    lit = [i for i in range(1, n_bulbs + 1) if bulbs[i]]

    expected = [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
    assert lit == expected, f"Expected lit bulbs {expected}, got {lit}"
    assert len(lit) == 10, f"Expected 10 lit bulbs, got {len(lit)}"
    assert len(lit) == math.isqrt(n_bulbs)

    # Verify divisor-parity explanation on the two teaching examples (#12 and #9)
    divisors_12 = [d for d in range(1, 13) if 12 % d == 0]
    divisors_9 = [d for d in range(1, 10) if 9 % d == 0]
    assert divisors_12 == [1, 2, 3, 4, 6, 12] and len(divisors_12) % 2 == 0
    assert divisors_9 == [1, 3, 9] and len(divisors_9) % 2 == 1
    assert not bulbs[12] and bulbs[9]

    if payload:
        if "lit_bulbs" in payload:
            assert list(payload["lit_bulbs"]) == expected
        if "answer_count" in payload:
            assert int(payload["answer_count"]) == 10
        if "answer" in payload:
            assert str(payload["answer"]) == "10 bulbs"

    return {
        "n_bulbs": n_bulbs,
        "lit_bulbs": lit,
        "lit_count": len(lit),
        "divisors_12": divisors_12,
        "divisors_9": divisors_9,
    }


EPISODE = EpisodeSpec(
    slug="quant_100_bulbs_demo",
    track="quant",
    title="The 100 Lightbulbs Puzzle",
    badge="Quant interview #02",
    has_host=True,
    host_persona="quant",
    payload={
        "episode_number": "#02",
        "n_bulbs": 100,
        "lit_bulbs": list(_FINAL_SQUARES),
        "answer_count": 10,
        "answer": "10 bulbs",
        "options": list(_OPTIONS),
        "correct_index": 0,
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 560],
        },
        "cover_blocks": [
            _quant_header("100 lightbulbs. 100 people toggle multiples."),
            _bulb_grid(
                lit_cells=_PASS_3_LIT,
                label="Pass 1 → 2 → 3 → ... → 100",
            ),
            {
                "id": "quant-choices",
                "type": "choice_pills",
                "props": {
                    "prompt": "How many bulbs stay ON?",
                    "options": list(_OPTIONS),
                    "x": 415,
                    "y": 1035,
                    "width": 590,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "100 lightbulbs. How many stay ON?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Citadel says that if you can solve this hundred-bulb puzzle, "
                "you can work with us. "
                "One hundred lightbulbs start off in a grid."
            ),
            pause_after=0.25,
            keywords={"off": "off"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="off", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 600],
                },
                "blocks": [
                    _quant_header("100 lightbulbs in a 10×10 grid"),
                    _bulb_grid(
                        lit_cells=[],
                        label="Start: all 100 bulbs OFF",
                    ),
                    {
                        "id": "hook-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "THE SETUP",
                            "lines": [
                                {"text": "100 lightbulbs in a {gold:10×10} grid", "bold": True, "size": 34},
                                {"text": "Every single bulb starts {muted:OFF}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="pass_1",
            scene="hook",
            style="explain",
            text="One hundred people walk past. Person one toggles every bulb on.",
            pause_after=0.25,
            keywords={"every": "every"},
            sfx=[
                SfxTrigger(kind="pop", anchor="every", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Pass 1: Toggle Every Bulb"),
                    _bulb_grid(
                        lit_cells=_PASS_1_LIT,
                        label="Person 1 toggles 1, 2, 3, ... → 100 ON",
                    ),
                    {
                        "id": "pass1-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "PASS 1 · EVERY 1ST",
                            "lines": [
                                {"text": "Person 1 flips {gold:1, 2, 3, ..., 100}", "bold": True, "size": 33},
                                {"text": "Currently lit: {gold:100 bulbs}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="pass_2",
            scene="hook",
            style="explain",
            text="Person two toggles every second bulb, turning the evens off.",
            pause_after=0.25,
            keywords={"second": "second"},
            sfx=[
                SfxTrigger(kind="click", anchor="second", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [620, 560],
                },
                "blocks": [
                    _quant_header("Pass 2: Toggle Every 2nd Bulb"),
                    _bulb_grid(
                        lit_cells=_PASS_2_LIT,
                        label="Person 2 toggles 2, 4, 6, ... → 50 ON",
                    ),
                    {
                        "id": "pass2-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "PASS 2 · EVERY 2ND",
                            "lines": [
                                {"text": "Person 2 flips {alt:2, 4, 6, ..., 100}", "bold": True, "size": 33},
                                {"text": "All evens turn OFF → {gold:50 bulbs} lit", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="pass_3",
            scene="hook",
            style="explain",
            text="Person three toggles every third bulb, all the way to person one hundred.",
            pause_after=0.30,
            keywords={"third": "third"},
            sfx=[
                SfxTrigger(kind="click", anchor="third", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [700, 560],
                },
                "blocks": [
                    _quant_header("Pass 3 → Pass 100"),
                    _bulb_grid(
                        lit_cells=_PASS_3_LIT,
                        label="Person 3 toggles 3, 6, 9, ... → continues to 100",
                    ),
                    {
                        "id": "pass3-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "PASS 3 ... PASS 100",
                            "lines": [
                                {"text": "Person 3 flips {gold:3, 6, 9, ..., 99}", "bold": True, "size": 33},
                                {"text": "Repeats all the way to {gold:Person 100}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="After all one hundred people pass, how many bulbs stay on?",
            pause_after=1.10,
            keywords={"many": "many"},
            sfx=[
                SfxTrigger(kind="pop", anchor="many", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("After All 100 Passes..."),
                    _bulb_grid(
                        lit_cells=_PASS_3_LIT,
                        label="100 passes total — how many stay ON?",
                    ),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "How many bulbs stay ON?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "inPause": False,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="pause_cta",
            scene="question",
            style="explain",
            text="Pause, and drop your guess.",
            pause_after=2.60,
            sfx=[
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.20, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.85, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=1.50, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=2.15, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("After All 100 Passes..."),
                    _bulb_grid(
                        lit_cells=_PASS_3_LIT,
                        label="100 passes total — how many stay ON?",
                    ),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "How many bulbs stay ON?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "pauseText": "Pause & drop your guess",
                            "pauseSeconds": 3,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="key_insight",
            scene="key_insight",
            style="explain",
            text=(
                "Don't simulate all one hundred passes. Just focus on one bulb. "
                "Bulb twelve is flipped by its divisors: one, two, three, four, six, and twelve."
            ),
            pause_after=0.40,
            keywords={"twelve": "twelve", "divisors": "divisors"},
            sfx=[
                SfxTrigger(kind="pop", anchor="twelve", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="draw", anchor="divisors", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [250, 470],
                },
                "blocks": [
                    _quant_header("Focus on ONE Bulb: #12"),
                    _bulb_grid(
                        lit_cells=_DIVISORS_12,
                        highlight_cells=[12],
                        label="Bulb #12 is toggled by its 6 divisors",
                    ),
                    {
                        "id": "insight-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "KEY INSIGHT · BULB #12",
                            "lines": [
                                {"text": "Toggles = {gold:divisors} of 12", "bold": True, "size": 34},
                                {"text": "Divisors: {good:1, 2, 3, 4, 6, 12}", "size": 31},
                                {"text": "6 flips total — does it stay ON?", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="pairing",
            scene="pairing",
            style="explain",
            text=(
                "Those divisors come in pairs: one times twelve, two times six, three times four. "
                "Even flips leave bulb twelve off."
            ),
            pause_after=0.50,
            keywords={"pairs": "pairs", "off": "off"},
            sfx=[
                SfxTrigger(kind="click", anchor="pairs", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="thud", anchor="off", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [250, 470],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Divisors Cancel in Pairs"),
                    _bulb_grid(
                        lit_cells=[],
                        highlight_cells=[12],
                        label="Bulb #12: 3 pairs (6 flips) → ends OFF",
                    ),
                    {
                        "id": "pairing-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "DIVISOR PAIRS",
                            "formulaBox": "1×12 · 2×6 · 3×4  (6 flips)",
                            "lines": [
                                {"text": "Each pair flips {gold:ON} then {warn:OFF}", "bold": True, "size": 31},
                                {"text": "Even flips → bulb #12 ends {warn:OFF}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="squares",
            scene="squares",
            style="twist",
            text=(
                "Now check bulb nine. One pairs with nine, but three times three pairs with itself! "
                "Odd toggles leave every perfect square on."
            ),
            pause_after=0.55,
            keywords={"itself": "itself", "square": "square"},
            sfx=[
                SfxTrigger(kind="draw", anchor="itself", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="chime", anchor="square", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [835, 420],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("The Twist: Perfect Squares!"),
                    _bulb_grid(
                        lit_cells=[9],
                        highlight_cells=[9],
                        label="Bulb #9: 1×9 and 3×3 (3 flips) → stays ON!",
                    ),
                    {
                        "id": "squares-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "PERFECT SQUARE · #9",
                            "formulaBox": "1×9 · 3×3  (3 flips = ODD!)",
                            "lines": [
                                {"text": "{gold:3} pairs with itself — unpaired flip!", "bold": True, "size": 31},
                                {"text": "Odd flips → perfect squares stay {good:ON}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="reveal_grid",
            scene="reveal_grid",
            style="twist",
            text=(
                "Up to one hundred, only the ten perfect squares have odd divisors, "
                "glowing gold across the grid."
            ),
            pause_after=0.55,
            keywords={"ten": "ten", "gold": "gold"},
            sfx=[
                SfxTrigger(kind="riser", anchor="ten", offset=-0.15, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="gold", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 620],
                },
                "blocks": [
                    _quant_header("Only the 10 Perfect Squares!"),
                    _bulb_grid(
                        lit_cells=_FINAL_SQUARES,
                        highlight_cells=_FINAL_SQUARES,
                        label="1, 4, 9, 16, 25, 36, 49, 64, 81, 100",
                    ),
                    {
                        "id": "reveal-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "SQUARES ≤ 100",
                            "formulaBox": "1², 2², 3², ..., 10²  →  10 bulbs",
                            "lines": [
                                {"text": "{good:10} squares stay {gold:ON} (odd flips)", "bold": True, "size": 31},
                                {"text": "{muted:90} non-squares end OFF (even flips)", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="answer",
            scene="answer",
            style="twist",
            text="So exactly ten bulbs remain on, the square root of one hundred.",
            pause_after=1.15,
            keywords={"ten": "ten"},
            sfx=[
                SfxTrigger(kind="chime", anchor="ten", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 1110],
                },
                "blocks": [
                    _quant_header("Final Answer"),
                    {
                        "id": "bulbs-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 385,
                            "width": 952,
                            "items": [
                                {"label": "Non-squares (even flips → OFF)", "pct": 90, "valueLabel": "90 bulbs", "tone": "alt"},
                                {"label": "Perfect squares (odd flips → ON)", "pct": 10, "valueLabel": "10 bulbs", "tone": "gold"},
                                {"label": "General rule for N bulbs", "pct": 10, "valueLabel": "⌊√N⌋ = 10", "tone": "good"},
                            ],
                        },
                    },
                    {
                        "id": "quant-choices-final",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "How many bulbs stay ON?",
                            "options": list(_OPTIONS),
                            "correctIndex": 0,
                            "showAnswer": True,
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "inPause": False,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="outro",
            scene="outro",
            style="outro",
            text=(
                "Follow for more quant interview puzzles. "
                "What if there are a thousand bulbs? Comment your answer."
            ),
            pause_after=0.35,
            sfx=[
                SfxTrigger(kind="pop", offset=0.05, gain_db=-12.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [620, 1110],
                },
                "blocks": [
                    _quant_header("Quant interview #02"),
                    _bulb_grid(
                        lit_cells=_FINAL_SQUARES,
                        label="⌊√100⌋ = 10 bulbs ON → scale to 1,000!",
                        zoom_out_p={"from": 0, "to": 1, "start": 0.15, "dur": 1.2},
                        target_rows=25,
                        target_cols=40,
                        zoom_badge="N = 1,000 bulbs · how many stay ON?",
                    ),
                    {
                        "id": "quant-outro",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "FOLLOW",
                            "lines": [
                                {"text": "Follow for more {gold:quant} puzzles!", "bold": True, "size": 35},
                                {"text": "Comment your answer for N = 1,000.", "tone": "muted", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
