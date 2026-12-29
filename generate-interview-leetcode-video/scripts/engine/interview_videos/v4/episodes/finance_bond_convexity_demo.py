"""Flagship Finance Episode #06: Why Positive Convexity Always Wins."""

from __future__ import annotations

import math
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

# Base bond parameters: 10-year bond at $100 par, y0 = 5%, D = 8, C = 80
_BASE_PRICE = 100.0
_BASE_YIELD_PCT = 5.0
_DURATION = 8.0
_CONVEXITY = 80.0

# Schematic preview curves (Frame 0, spoiler-free: no $84/$116/$85.6/$117.6 values)
_PREVIEW_CURVES = [
    {
        "label": "Linear?",
        "tone": "warn",
        "dashed": True,
        "strokeWidth": 3.5,
        "points": [
            [1.0, 132.0],
            [3.0, 116.0],
            {"x": 5.0, "y": 100.0, "highlight": True},
            [7.0, 84.0],
            [9.0, 68.0],
        ],
    },
    {
        "label": "Real Bond?",
        "tone": "gold",
        "strokeWidth": 4.8,
        "points": [
            [1.0, 138.4],
            [3.0, 117.6],
            {"x": 5.0, "y": 100.0, "highlight": True},
            [7.0, 85.6],
            [9.0, 74.4],
        ],
    },
]

# Question curves (shows $100 base and ±2% linear predictions without spoiling convex values)
_QUESTION_CURVES = [
    {
        "label": "Linear (D=8)",
        "tone": "warn",
        "dashed": True,
        "strokeWidth": 3.5,
        "points": [
            [1.0, 132.0],
            {"x": 3.0, "y": 116.0, "label": "$116"},
            {"x": 5.0, "y": 100.0, "label": "$100", "highlight": True},
            {"x": 7.0, "y": 84.0, "label": "$84"},
            [9.0, 68.0],
        ],
    },
    {
        "label": "Real Bond",
        "tone": "gold",
        "strokeWidth": 4.8,
        "points": [
            [1.0, 138.4],
            [3.0, 117.6],
            {"x": 5.0, "y": 100.0, "highlight": True},
            [7.0, 85.6],
            [9.0, 74.4],
        ],
    },
]

# Solved proof curves (exact D=8, C=80 prices at ±2% and ±4%)
_SOLVED_CURVES = [
    {
        "label": "Linear",
        "tone": "warn",
        "dashed": True,
        "strokeWidth": 3.5,
        "points": [
            [1.0, 132.0],
            [3.0, 116.0],
            {"x": 5.0, "y": 100.0, "highlight": True},
            [7.0, 84.0],
            [9.0, 68.0],
        ],
    },
    {
        "label": "Real Bond",
        "tone": "gold",
        "strokeWidth": 5.0,
        "points": [
            [1.0, 138.4],
            {"x": 3.0, "y": 117.6, "label": "$117.6 (+17.6%)", "highlight": True},
            {"x": 5.0, "y": 100.0, "label": "$100", "highlight": True},
            {"x": 7.0, "y": 85.6, "label": "$85.6 (-14.4%)", "highlight": True},
            [9.0, 74.4],
        ],
    },
]

# Outro curves (clean labels so animated shockPoint at Δy=+4% stands out)
_OUTRO_CURVES = [
    {
        "label": "Linear",
        "tone": "warn",
        "dashed": True,
        "strokeWidth": 3.5,
        "points": [
            [1.0, 132.0],
            [3.0, 116.0],
            {"x": 5.0, "y": 100.0, "highlight": True},
            [7.0, 84.0],
            [9.0, 68.0],
        ],
    },
    {
        "label": "Real Bond",
        "tone": "gold",
        "strokeWidth": 5.0,
        "points": [
            [1.0, 138.4],
            [3.0, 117.6],
            {"x": 5.0, "y": 100.0, "label": "$100", "highlight": True},
            {"x": 7.0, "y": 85.6, "label": "+2%", "highlight": True},
            [9.0, 74.4],
        ],
    },
]


def _hook_header(
    *,
    setup_line: str = "Price $100 · Duration 8 · Yield Shock ±2%",
    question_line: str = "Does it win {gold:both ways}?",
    setup_beat: str | None = None,
    question_beat: str | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "kicker": "BLACKROCK INTERVIEW",
        "setupLine": setup_line,
        "questionLine": question_line,
        "y": 192,
        "x": 60,
        "width": 960,
    }
    if setup_beat is not None:
        props["setupBeat"] = setup_beat
    if question_beat is not None:
        props["questionBeat"] = question_beat
    return {
        "id": "finance-hook",
        "type": "finance_hook",
        "props": props,
    }


def _concept_header(
    prefix: str = "Bond",
    keyword: str = "Convexity",
    subtitle: str = "",
) -> dict[str, Any]:
    return {
        "id": "concept-header",
        "type": "concept_header",
        "props": {
            "prefix": prefix,
            "keyword": keyword,
            "subtitle": subtitle,
            "y": 200,
            "x": 60,
            "width": 960,
        },
    }


def _curve_chart(
    *,
    block_id: str = "convexity-curve",
    title: str = "Bond Price vs. Yield",
    curves: list[dict[str, Any]],
    y: int = 420,
    height: int = 470,
    draw_beat: str | None = None,
    draw_p: float | None = None,
    shock_point: dict[str, Any] | None = None,
    shock_p: float | dict[str, Any] | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "title": title,
        "curves": curves,
        "xLabel": "Yield (%)",
        "yLabel": "Price",
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if draw_beat is not None:
        props["drawBeat"] = draw_beat
        props["drawDur"] = 1.05
    elif draw_p is not None:
        props["drawP"] = draw_p
    if shock_point is not None:
        props["shockPoint"] = shock_point
    if shock_p is not None:
        props["shockP"] = shock_p
    return {
        "id": block_id,
        "type": "curve_chart",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Independently verify duration + convexity bond pricing at ±2% and ±4% yield shocks."""
    data = EPISODE.payload if payload is None else payload

    price = float(data["price"])
    duration = float(data["duration"])
    convexity = float(data["convexity"])
    dy2 = float(data["shock_2pct"])
    dy4 = float(data["shock_4pct"])

    assert math.isclose(price, 100.0, abs_tol=1e-9), f"Expected price == 100, got {price}"
    assert math.isclose(duration, 8.0, abs_tol=1e-9), f"Expected duration == 8, got {duration}"
    assert math.isclose(convexity, 80.0, abs_tol=1e-9), f"Expected convexity == 80, got {convexity}"
    assert math.isclose(dy2, 0.02, abs_tol=1e-9), f"Expected shock_2pct == 0.02, got {dy2}"
    assert math.isclose(dy4, 0.04, abs_tol=1e-9), f"Expected shock_4pct == 0.04, got {dy4}"

    # ±2% shock arithmetic: ΔP/P ≈ -D·Δy + 0.5·C·(Δy)²
    lin_move_2 = duration * dy2
    bonus_2 = 0.5 * convexity * (dy2 ** 2)
    lin_up_pct_2 = -lin_move_2
    lin_down_pct_2 = lin_move_2
    conv_up_pct_2 = -lin_move_2 + bonus_2
    conv_down_pct_2 = lin_move_2 + bonus_2

    lin_up_price_2 = price * (1.0 + lin_up_pct_2)
    lin_down_price_2 = price * (1.0 + lin_down_pct_2)
    conv_up_price_2 = price * (1.0 + conv_up_pct_2)
    conv_down_price_2 = price * (1.0 + conv_down_pct_2)

    assert math.isclose(lin_move_2, 0.16, abs_tol=1e-9)
    assert math.isclose(bonus_2, 0.016, abs_tol=1e-9)
    assert math.isclose(conv_up_pct_2, -0.144, abs_tol=1e-9)
    assert math.isclose(conv_down_pct_2, 0.176, abs_tol=1e-9)
    assert math.isclose(lin_up_price_2, 84.0, abs_tol=1e-9)
    assert math.isclose(lin_down_price_2, 116.0, abs_tol=1e-9)
    assert math.isclose(conv_up_price_2, 85.6, abs_tol=1e-9)
    assert math.isclose(conv_down_price_2, 117.6, abs_tol=1e-9)
    assert conv_up_price_2 > lin_up_price_2 and conv_down_price_2 > lin_down_price_2

    assert math.isclose(float(data["linear_move_2pct"]), lin_move_2, abs_tol=1e-9)
    assert math.isclose(float(data["convexity_bonus_2pct"]), bonus_2, abs_tol=1e-9)
    assert math.isclose(float(data["convex_up_pct_2pct"]), conv_up_pct_2, abs_tol=1e-9)
    assert math.isclose(float(data["convex_down_pct_2pct"]), conv_down_pct_2, abs_tol=1e-9)
    assert math.isclose(float(data["convex_up_price_2pct"]), conv_up_price_2, abs_tol=1e-9)
    assert math.isclose(float(data["convex_down_price_2pct"]), conv_down_price_2, abs_tol=1e-9)

    # ±4% outro shock arithmetic: doubling Δy quadruples 0.5·C·(Δy)²
    lin_move_4 = duration * dy4
    bonus_4 = 0.5 * convexity * (dy4 ** 2)
    conv_up_pct_4 = -lin_move_4 + bonus_4
    conv_down_pct_4 = lin_move_4 + bonus_4
    conv_up_price_4 = price * (1.0 + conv_up_pct_4)
    conv_down_price_4 = price * (1.0 + conv_down_pct_4)
    bonus_ratio = bonus_4 / bonus_2

    assert math.isclose(lin_move_4, 0.32, abs_tol=1e-9)
    assert math.isclose(bonus_4, 0.064, abs_tol=1e-9)
    assert math.isclose(conv_up_pct_4, -0.256, abs_tol=1e-9)
    assert math.isclose(conv_down_pct_4, 0.384, abs_tol=1e-9)
    assert math.isclose(conv_up_price_4, 74.4, abs_tol=1e-9)
    assert math.isclose(conv_down_price_4, 138.4, abs_tol=1e-9)
    assert math.isclose(bonus_ratio, 4.0, abs_tol=1e-9)
    assert conv_up_price_4 > price * (1.0 - lin_move_4)
    assert conv_down_price_4 > price * (1.0 + lin_move_4)

    assert math.isclose(float(data["linear_move_4pct"]), lin_move_4, abs_tol=1e-9)
    assert math.isclose(float(data["convexity_bonus_4pct"]), bonus_4, abs_tol=1e-9)
    assert math.isclose(float(data["convex_up_pct_4pct"]), conv_up_pct_4, abs_tol=1e-9)
    assert math.isclose(float(data["convex_down_pct_4pct"]), conv_down_pct_4, abs_tol=1e-9)
    assert math.isclose(float(data["convex_up_price_4pct"]), conv_up_price_4, abs_tol=1e-9)
    assert math.isclose(float(data["convex_down_price_4pct"]), conv_down_price_4, abs_tol=1e-9)
    assert math.isclose(float(data["bonus_multiplier_4pct"]), bonus_ratio, abs_tol=1e-9)

    assert str(data["answer"]) == "Yes, both ways"

    return {
        "price": price,
        "duration": duration,
        "convexity": convexity,
        "linear_move_2pct": round(lin_move_2, 6),
        "convexity_bonus_2pct": round(bonus_2, 6),
        "convex_up_pct_2pct": round(conv_up_pct_2, 6),
        "convex_down_pct_2pct": round(conv_down_pct_2, 6),
        "convex_up_price_2pct": round(conv_up_price_2, 2),
        "convex_down_price_2pct": round(conv_down_price_2, 2),
        "linear_move_4pct": round(lin_move_4, 6),
        "convexity_bonus_4pct": round(bonus_4, 6),
        "convex_up_pct_4pct": round(conv_up_pct_4, 6),
        "convex_down_pct_4pct": round(conv_down_pct_4, 6),
        "convex_up_price_4pct": round(conv_up_price_4, 2),
        "convex_down_price_4pct": round(conv_down_price_4, 2),
        "bonus_multiplier_4pct": round(bonus_ratio, 6),
        "answer": "Yes, both ways",
    }


EPISODE = EpisodeSpec(
    slug="finance_bond_convexity_demo",
    track="finance",
    title="Why Positive Convexity Always Wins",
    badge="Finance class #06",
    has_host=True,
    host_persona="finance",
    payload={
        "price": _BASE_PRICE,
        "maturity_years": 10,
        "base_yield": _BASE_YIELD_PCT / 100.0,
        "duration": _DURATION,
        "convexity": _CONVEXITY,
        "shock_2pct": 0.02,
        "linear_move_2pct": 0.16,
        "convexity_bonus_2pct": 0.016,
        "linear_up_price_2pct": 84.0,
        "linear_down_price_2pct": 116.0,
        "convex_up_pct_2pct": -0.144,
        "convex_down_pct_2pct": 0.176,
        "convex_up_price_2pct": 85.6,
        "convex_down_price_2pct": 117.6,
        "shock_4pct": 0.04,
        "linear_move_4pct": 0.32,
        "convexity_bonus_4pct": 0.064,
        "convex_up_pct_4pct": -0.256,
        "convex_down_pct_4pct": 0.384,
        "convex_up_price_4pct": 74.4,
        "convex_down_price_4pct": 138.4,
        "bonus_multiplier_4pct": 4.0,
        "answer": "Yes, both ways",
        "outro_answer": "Quadruples (4x, +6.4%)",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 610],
        },
        "cover_blocks": [
            _hook_header(),
            _curve_chart(
                block_id="convexity-cover-chart",
                title="Bond Price vs. Yield",
                curves=_QUESTION_CURVES,
                y=425,
                height=465,
                draw_p=1.0,
            ),
            {
                "id": "convexity-decision",
                "type": "binary_decision",
                "props": {
                    "leftLabel": "Yes, both ways",
                    "rightLabel": "Only when rates fall",
                    "leftTone": "good",
                    "rightTone": "warn",
                    "x": 400,
                    "y": 975,
                    "width": 610,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "Duration 8, yield moves ±2%. Does convexity beat linear both ways?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "BlackRock says that if you can solve this bond pricing puzzle, "
                "you can work with us."
            ),
            pause_after=0.35,
            keywords={
                "puzzle": "bond pricing puzzle",
            },
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="puzzle", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [560, 620],
                },
                "blocks": [
                    _hook_header(
                        setup_line="Bond Price vs. Yield · Straight vs. Curved",
                        question_line="Bond Pricing {gold:Puzzle}",
                        setup_beat="puzzle",
                        question_beat="puzzle",
                    ),
                    _curve_chart(
                        block_id="convexity-preview",
                        title="Bond Price vs. Yield",
                        curves=_PREVIEW_CURVES,
                        y=425,
                        height=465,
                        draw_beat="puzzle",
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text=(
                "A ten-year bond at one hundred dollars has duration eight. "
                "Yields jump two percent up or down. "
                "Linear math predicts sixteen percent, yet the real bond wins. "
                "Does convexity help both ways, or only when rates fall?"
            ),
            pause_after=1.05,
            keywords={
                "bond": "one hundred dollars",
                "shock": "two percent",
                "both_ways": "both ways",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="bond", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="draw", anchor="shock", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="both_ways", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _hook_header(
                        setup_line="Price $100 · Duration 8 · Yield Shock ±2%",
                        question_line="Does it win {gold:both ways}?",
                        setup_beat="bond",
                        question_beat="both_ways",
                    ),
                    _curve_chart(
                        block_id="convexity-question",
                        title="Linear Duration (±16%) vs. Real Bond",
                        curves=_QUESTION_CURVES,
                        y=425,
                        height=465,
                        draw_beat="shock",
                    ),
                    {
                        "id": "convexity-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "Yes, both ways",
                            "rightLabel": "Only when rates fall",
                            "leftTone": "good",
                            "rightTone": "warn",
                            "optionsBeat": "both_ways",
                            "x": 400,
                            "y": 975,
                            "width": 610,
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
            text="Pause, and lock in your answer.",
            pause_after=2.55,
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
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _hook_header(),
                    _curve_chart(
                        block_id="convexity-question",
                        title="Linear Duration (±16%) vs. Real Bond",
                        curves=_QUESTION_CURVES,
                        y=425,
                        height=465,
                        draw_p=1.0,
                    ),
                    {
                        "id": "convexity-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "Yes, both ways",
                            "rightLabel": "Only when rates fall",
                            "leftTone": "good",
                            "rightTone": "warn",
                            "x": 400,
                            "y": 975,
                            "width": 610,
                            "pauseText": "Pause & lock in",
                            "pauseSeconds": 3,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="trap",
            scene="trap",
            style="twist",
            text=(
                "Most say it only helps when rates fall. "
                "That fails. "
                "Positive convexity curves upward on both sides."
            ),
            pause_after=0.45,
            keywords={
                "fails": "That fails",
                "upward": "curves upward",
            },
            sfx=[
                SfxTrigger(kind="stamp", anchor="fails", offset=0.0, gain_db=-7.5),
                SfxTrigger(kind="pop", anchor="upward", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [760, 1030],
                },
                "blocks": [
                    _hook_header(),
                    _curve_chart(
                        block_id="convexity-question",
                        title="Linear Duration (±16%) vs. Real Bond",
                        curves=_QUESTION_CURVES,
                        y=425,
                        height=465,
                        draw_p=1.0,
                    ),
                    {
                        "id": "convexity-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "Yes, both ways",
                            "rightLabel": "Only when rates fall",
                            "leftTone": "good",
                            "rightTone": "warn",
                            "x": 400,
                            "y": 975,
                            "width": 610,
                            "inPause": False,
                            "failedSide": "right",
                            "stampText": "FAILED",
                            "stampBeat": "fails",
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="concept",
            scene="concept",
            style="explain",
            text=(
                "Use the second-order formula. "
                "Duration gives the straight-line slope. "
                "Convexity adds half times C, times delta y squared."
            ),
            pause_after=0.45,
            keywords={
                "duration": "Duration gives",
                "convexity": "Convexity adds",
                "squared": "delta y squared",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="duration", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="convexity", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="squared", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 620],
                },
                "blocks": [
                    _concept_header("Bond", "Convexity", "Second-Order Price Approximation"),
                    {
                        "id": "convexity-formula",
                        "type": "formula_pills",
                        "props": {
                            "formulaHtml": "{gold:ΔP/P} ≈ {warn:−D·Δy} + {good:½·C·(Δy)²}",
                            "x": 60,
                            "y": 350,
                            "width": 960,
                            "initialRevealCount": 0,
                            "revealBeats": ["duration", "convexity", "squared"],
                            "rows": [
                                {
                                    "pill": "−D·Δy",
                                    "label": "Linear duration slope (D = 8)",
                                    "value": "±16.0%",
                                    "tone": "warn",
                                },
                                {
                                    "pill": "+½·C·(Δy)²",
                                    "label": "Convexity curvature (C = 80)",
                                    "value": "+1.6%",
                                    "tone": "good",
                                },
                                {
                                    "pill": "(Δy)² > 0",
                                    "label": "Squared shock is always positive",
                                    "value": "Both ways",
                                    "tone": "gold",
                                },
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="visual_proof",
            scene="visual_proof",
            style="explain",
            text=(
                "Plot price against yield. "
                "The dashed duration tangent hits eighty-four or one sixteen. "
                "The solid gold bond curve stays strictly above it."
            ),
            pause_after=0.45,
            keywords={
                "tangent": "dashed duration",
                "linear_pts": "eighty-four",
                "gold_curve": "solid gold bond",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="tangent", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="linear_pts", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="gold_curve", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [640, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Bond", "Convexity", "Price Curve vs. Duration Tangent"),
                    _curve_chart(
                        block_id="convexity-proof",
                        title="Price-Yield Curve (D = 8, C = 80)",
                        curves=_SOLVED_CURVES,
                        y=356,
                        height=470,
                        draw_beat="tangent",
                    ),
                    {
                        "id": "convexity-table",
                        "type": "compact_table",
                        "props": {
                            "x": 405,
                            "y": 985,
                            "width": 605,
                            "columns": ["Yield Shock", "Linear", "Convex"],
                            "revealBeats": ["linear_pts", "gold_curve"],
                            "rows": [
                                ["+2% (Rates Up)", "{warn:-16.0%}", "{good:-14.4%}"],
                                ["-2% (Rates Down)", "{alt:+16.0%}", "{good:+17.6%}"],
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="calc",
            scene="calc",
            style="explain",
            text=(
                "At convexity eighty, a two percent shock adds one point six percent. "
                "Losses shrink to fourteen point four, and gains hit seventeen point six."
            ),
            pause_after=0.45,
            keywords={
                "bonus": "one point six",
                "cushion": "fourteen point four",
                "boost": "seventeen point six",
            },
            sfx=[
                SfxTrigger(kind="riser", anchor="bonus", offset=-0.12, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="cushion", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="boost", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [760, 620],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Bond", "Convexity", "The +1.6% Convexity Cushion"),
                    _curve_chart(
                        block_id="convexity-proof",
                        title="Price-Yield Curve (D = 8, C = 80)",
                        curves=_SOLVED_CURVES,
                        y=356,
                        height=470,
                        draw_p=1.0,
                    ),
                    {
                        "id": "convexity-calc-table",
                        "type": "compact_table",
                        "props": {
                            "x": 405,
                            "y": 965,
                            "width": 605,
                            "columns": ["Scenario", "Linear", "Convex"],
                            "revealBeats": ["cushion", "boost", "bonus"],
                            "rows": [
                                ["+2% Rates", "{warn:-16.0%}", "{good:-14.4%}"],
                                ["-2% Rates", "{alt:+16.0%}", "{good:+17.6%}"],
                                {
                                    "cells": ["Convexity Edge", "0.0%", "{gold:+1.6%}"],
                                    "highlight": True,
                                },
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="verdict",
            scene="answer",
            style="twist",
            text=(
                "Yes, both ways. "
                "Convexity cushions rate hikes, and amplifies gains when rates fall."
            ),
            pause_after=0.90,
            keywords={
                "both_ways": "both ways",
                "amplifies": "amplifies gains",
            },
            sfx=[
                SfxTrigger(kind="chime", anchor="both_ways", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _curve_chart(
                        block_id="convexity-verdict-chart",
                        title="Positive Convexity Always Wins",
                        curves=_SOLVED_CURVES,
                        y=198,
                        height=445,
                        draw_p=1.0,
                    ),
                    {
                        "id": "verdict-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "Yes, both ways",
                            "rightLabel": "Only when rates fall",
                            "leftTone": "good",
                            "rightTone": "warn",
                            "x": 140,
                            "y": 685,
                            "width": 800,
                            "winnerSide": "left",
                            "inPause": False,
                        },
                    },
                    {
                        "id": "verdict-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 405,
                            "y": 1015,
                            "width": 605,
                            "badge": "FINAL VERDICT",
                            "revealBeats": ["both_ways", "amplifies"],
                            "lines": [
                                {
                                    "text": "{good:Yes, both ways ✓} · {gold:+1.6% Edge}",
                                    "bold": True,
                                    "size": 34,
                                },
                                {
                                    "text": "Cushions losses & amplifies gains.",
                                    "size": 29,
                                },
                            ],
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
                "Now double the rate shock from two percent to four percent. "
                "Does the convexity bonus double, or quadruple? "
                "Drop your answer below."
            ),
            pause_after=0.35,
            keywords={
                "four_pct": "four percent",
                "quadruple": "quadruple",
            },
            sfx=[
                SfxTrigger(kind="whoosh", anchor="four_pct", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="quadruple", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [840, 560],
                },
                "blocks": [
                    _concept_header("Bond", "Convexity", "Finance class #06"),
                    _curve_chart(
                        block_id="convexity-outro-chart",
                        title="Rate Shock Doubled: ±2% → ±4%",
                        curves=_OUTRO_CURVES,
                        y=356,
                        height=470,
                        draw_p=1.0,
                        shock_point={
                            "curveIndex": 1,
                            "fromT": 0.75,
                            "toT": 1.0,
                            "tone": "gold",
                            "deltaLabel": "Δy = +4% · Bonus ?",
                        },
                        shock_p={
                            "from": 0,
                            "to": 1,
                            "beat": "four_pct",
                            "dur": 0.85,
                        },
                    ),
                    {
                        "id": "outro-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 405,
                            "y": 1005,
                            "width": 605,
                            "badge": "YOUR TURN",
                            "revealBeats": ["four_pct", "quadruple"],
                            "lines": [
                                {
                                    "text": "Rate shock doubles {gold:2% → 4%}",
                                    "bold": True,
                                    "size": 34,
                                },
                                {
                                    "text": "Bonus {alt:2×} or {gold:4×}? Drop it below!",
                                    "size": 30,
                                },
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the Finance Episode #06 specification."""
    return EPISODE
