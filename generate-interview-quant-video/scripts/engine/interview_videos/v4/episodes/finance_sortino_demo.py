"""Flagship Finance Episode #02: The Sortino Ratio — Broadcom vs. Walmart."""

from __future__ import annotations

import math
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

# 5-year cumulative growth index (baseline = 100 -> 0%)
# Broadcom: +425% (525), Walmart: +178% (278)
_BROADCOM_SERIES = [100.0, 138.0, 124.0, 218.0, 342.0, 410.0, 468.0, 525.0]
_WALMART_SERIES = [100.0, 118.0, 129.0, 148.0, 174.0, 205.0, 241.0, 278.0]

# Period returns for Broadcom showing upside surges (+43% at index 8) vs. downside drops
_BROADCOM_BARS = [
    {"value": 14, "label": "+14%"},
    {"value": -8, "label": "-8%"},
    {"value": 22, "label": "+22%"},
    {"value": -12, "label": "-12%"},
    {"value": 19, "label": "+19%"},
    {"value": -6, "label": "-6%"},
    {"value": 28, "label": "+28%"},
    {"value": -11, "label": "-11%"},
    {"value": 43, "label": "+43%"},
    {"value": 16, "label": "+16%"},
]


def _hook_header() -> dict:
    return {
        "id": "finance-hook",
        "type": "finance_hook",
        "props": {
            "kicker": "CLASSIC INTERVIEW QUESTION",
            "setupLine": "Broadcom has a lower Sharpe than Walmart.",
            "questionLine": "Do you {good:buy} Broadcom?",
            "y": 192,
            "x": 60,
            "width": 960,
        },
    }


def _line_chart(*, animate: bool = False) -> dict:
    props: dict = {
        "title": "5-Year Return: Broadcom vs. Walmart",
        "baseline": 100,
        "yLabels": [
            {"value": 100, "label": "0%"},
            {"value": 278, "label": "+178%"},
            {"value": 525, "label": "+425%"},
        ],
        "series": [
            {
                "name": "Broadcom",
                "endLabel": "+425%",
                "tone": "gold",
                "values": _BROADCOM_SERIES,
                "strokeWidth": 5.0,
            },
            {
                "name": "Walmart",
                "endLabel": "+178%",
                "tone": "alt",
                "values": _WALMART_SERIES,
                "strokeWidth": 4.2,
            },
        ],
        "calloutBox": {
            "lines": [
                "AVGO {gold:39%/yr} · Sharpe {warn:0.85}",
                "WMT {alt:23%/yr} · Sharpe {good:0.86}",
            ]
        },
        "x": 60,
        "y": 402,
        "width": 960,
        "height": 460,
    }
    if animate:
        props["drawStart"] = 0.2
        props["drawDur"] = 4.2
    else:
        props["drawP"] = 1.0
    return {
        "id": "sortino-line-chart",
        "type": "glow_line_chart",
        "props": props,
    }


def _concept_header(subtitle: str = "") -> dict:
    return {
        "id": "concept-header",
        "type": "concept_header",
        "props": {
            "prefix": "the",
            "keyword": "Sortino Ratio",
            "subtitle": subtitle,
            "y": 200,
            "x": 60,
            "width": 960,
        },
    }


def _bar_breakdown(
    *,
    y: int = 356,
    height: int = 465,
    dim_p: float | None = None,
    dim_beat: str | None = None,
    stamp_text: str = "",
    stamp_p: float | None = None,
    stamp_beat: str | None = None,
    highlight_idx: int = 8,
) -> dict:
    props: dict = {
        "bars": _BROADCOM_BARS,
        "highlightIdx": highlight_idx,
        "x": 60,
        "y": y,
        "width": 960,
        "height": height,
    }
    if dim_p is not None:
        props["dimPositiveP"] = dim_p
    elif dim_beat is not None:
        props["dimBeat"] = dim_beat
        props["dimDur"] = 0.60
    if stamp_text:
        props["stampText"] = stamp_text
    if stamp_p is not None:
        props["stampP"] = stamp_p
    elif stamp_beat is not None:
        props["stampBeat"] = stamp_beat
        props["stampDur"] = 0.36
    return {
        "id": "sortino-bars",
        "type": "bar_breakdown",
        "props": props,
    }


def verify_sortino(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Broadcom vs. Walmart Sharpe trap and Sortino ratio reversal."""
    data = EPISODE.payload if payload is None else payload

    rf = float(data["rf"])
    avgo_ret = float(data["broadcom_return"])
    wmt_ret = float(data["walmart_return"])
    avgo_vol = float(data["broadcom_vol"])
    wmt_vol = float(data["walmart_vol"])
    avgo_down = float(data["broadcom_downside_vol"])
    wmt_down = float(data["walmart_downside_vol"])

    assert avgo_vol > 0 and wmt_vol > 0
    assert avgo_down > 0 and wmt_down > 0
    assert avgo_down < avgo_vol and wmt_down < wmt_vol

    avgo_sharpe = (avgo_ret - rf) / avgo_vol
    wmt_sharpe = (wmt_ret - rf) / wmt_vol
    avgo_sortino = (avgo_ret - rf) / avgo_down
    wmt_sortino = (wmt_ret - rf) / wmt_down

    # Confirm the Sharpe trap: Broadcom scores lower than Walmart
    assert avgo_sharpe < wmt_sharpe, (
        f"Expected Broadcom Sharpe ({avgo_sharpe:.4f}) < Walmart Sharpe ({wmt_sharpe:.4f})"
    )
    assert math.isclose(round(avgo_sharpe, 2), 0.85, abs_tol=1e-9), (
        f"Expected Broadcom Sharpe ~0.85, got {avgo_sharpe:.4f}"
    )
    assert math.isclose(round(wmt_sharpe, 2), 0.86, abs_tol=1e-9), (
        f"Expected Walmart Sharpe ~0.86, got {wmt_sharpe:.4f}"
    )

    # Confirm the Sortino reversal: Broadcom beats Walmart on downside-adjusted return
    assert avgo_sortino > wmt_sortino, (
        f"Expected Broadcom Sortino ({avgo_sortino:.4f}) > Walmart Sortino ({wmt_sortino:.4f})"
    )
    assert math.isclose(round(avgo_sortino, 2), 1.84, abs_tol=1e-9), (
        f"Expected Broadcom Sortino ~1.84, got {avgo_sortino:.4f}"
    )
    assert math.isclose(round(wmt_sortino, 2), 1.58, abs_tol=1e-9), (
        f"Expected Walmart Sortino ~1.58, got {wmt_sortino:.4f}"
    )

    decision = "BUY" if avgo_sortino > wmt_sortino else "DON'T BUY"
    assert decision == data.get("decision", "BUY"), (
        f"Expected decision {data.get('decision')!r}, got {decision!r}"
    )

    return {
        "broadcom_sharpe": round(avgo_sharpe, 4),
        "walmart_sharpe": round(wmt_sharpe, 4),
        "broadcom_sortino": round(avgo_sortino, 4),
        "walmart_sortino": round(wmt_sortino, 4),
        "decision": decision,
    }


EPISODE = EpisodeSpec(
    slug="finance_sortino_demo",
    track="finance",
    title="The Sortino Ratio: Broadcom vs. Walmart",
    badge="Finance class #02",
    has_host=True,
    host_persona="finance",
    payload={
        "rf": 4.0,
        "broadcom_return": 39.0,
        "broadcom_5y_return": 425.0,
        "broadcom_vol": 41.0,
        "broadcom_downside_vol": 19.0,
        "broadcom_sharpe": 0.85,
        "broadcom_sortino": 1.84,
        "walmart_return": 23.0,
        "walmart_5y_return": 178.0,
        "walmart_vol": 22.0,
        "walmart_downside_vol": 12.0,
        "walmart_sharpe": 0.86,
        "walmart_sortino": 1.58,
        "decision": "BUY",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 610],
        },
        "cover_blocks": [
            _hook_header(),
            _line_chart(animate=False),
            {
                "id": "sortino-decision",
                "type": "binary_decision",
                "props": {
                    "leftLabel": "BUY",
                    "rightLabel": "DON'T BUY",
                    "x": 415,
                    "y": 1030,
                    "width": 590,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "Broadcom has a lower Sharpe than Walmart. Do you buy Broadcom?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "BlackRock says that if you can solve this Sortino puzzle, "
                "you can work with us. "
                "Broadcom returned thirty-nine percent a year, "
                "up four hundred twenty-five percent in five years. "
                "Walmart returned twenty-three percent. "
                "With four percent risk-free, Broadcom's Sharpe is zero point eight five, "
                "versus Walmart's zero point eight six."
            ),
            pause_after=0.35,
            keywords={"broadcom": "Broadcom", "sharpe": "Sharpe"},
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="sharpe", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [580, 590],
                },
                "blocks": [
                    _hook_header(),
                    _line_chart(animate=True),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="Broadcom has a lower Sharpe ratio than Walmart. Do you buy Broadcom?",
            pause_after=1.10,
            keywords={"buy": "buy"},
            sfx=[
                SfxTrigger(kind="pop", anchor="buy", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _hook_header(),
                    _line_chart(animate=False),
                    {
                        "id": "sortino-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "BUY",
                            "rightLabel": "DON'T BUY",
                            "x": 415,
                            "y": 1030,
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
            text="Pause, and give it a try.",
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
                    _hook_header(),
                    _line_chart(animate=False),
                    {
                        "id": "sortino-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "BUY",
                            "rightLabel": "DON'T BUY",
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "pauseText": "Pause & give it a try",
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
                "Naive Sharpe says don't buy. Instant fail. "
                "Why? Because total volatility counts every swing, "
                "even a massive forty-three percent surge."
            ),
            pause_after=0.50,
            keywords={"fail": "fail", "surge": "surge"},
            sfx=[
                SfxTrigger(kind="stamp", anchor="fail", offset=0.0, gain_db=-7.5),
                SfxTrigger(kind="pop", anchor="surge", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [850, 1090],
                },
                "blocks": [
                    _hook_header(),
                    _line_chart(animate=False),
                    {
                        "id": "sortino-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "BUY",
                            "rightLabel": "DON'T BUY",
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "failedSide": "right",
                            "stampText": "FAILED",
                            "stampBeat": "fail",
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="downside_bars",
            scene="downside_bars",
            style="explain",
            text=(
                "Sharpe literally punishes a stock for going up too fast! "
                "Strip out every positive bar, and only true downside drops remain: "
                "nineteen percent for Broadcom, twelve for Walmart."
            ),
            pause_after=0.50,
            keywords={"punishes": "punishes", "strip": "Strip", "nineteen": "nineteen"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="stamp", anchor="punishes", offset=0.0, gain_db=-9.5),
                SfxTrigger(kind="pop", anchor="strip", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [760, 520],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Upside Is Not Risk"),
                    _bar_breakdown(
                        y=356,
                        height=465,
                        dim_beat="strip",
                        stamp_text="RISK?",
                        stamp_beat="punishes",
                        highlight_idx=8,
                    ),
                    {
                        "id": "downside-table",
                        "type": "compact_table",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "columns": ["Stock", "Total σ", "Down σ"],
                            "rows": [
                                {"cells": ["Broadcom", "41%", "{good:19%}"], "highlight": True},
                                ["Walmart", "22%", "{alt:12%}"],
                            ],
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
                "That is the Sortino ratio: return minus the four percent risk-free rate, "
                "divided strictly by downside volatility, never upside gains."
            ),
            pause_after=0.45,
            keywords={
                "sortino": "Sortino",
                "excess": "return",
                "risk_free": "four",
                "downside": "downside",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="sortino", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="excess", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="risk_free", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="downside", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 620],
                },
                "blocks": [
                    _concept_header(),
                    {
                        "id": "sortino-formula",
                        "type": "formula_pills",
                        "props": {
                            "formulaHtml": "{gold:So} = ({good:R} − r_f) / {warn:σ_down}",
                            "x": 60,
                            "y": 324,
                            "width": 960,
                            "initialRevealCount": 0,
                            "revealBeats": [
                                "sortino",
                                "excess",
                                "risk_free",
                                "downside",
                            ],
                            "rows": [
                                {"pill": "So", "label": "Sortino ratio (higher wins)", "value": "?", "tone": "gold"},
                                {"pill": "R", "label": "Annualized return", "value": "39% vs 23%", "tone": "good"},
                                {"pill": "rf", "label": "Risk-free rate", "value": "4%", "tone": "cream"},
                                {"pill": "σ_down", "label": "Downside-only volatility", "value": "19% vs 12%", "tone": "warn"},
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
                "Run the numbers. Broadcom scores thirty-five over nineteen, "
                "which is one point eight four. "
                "Walmart scores nineteen over twelve, or one point five eight."
            ),
            pause_after=0.55,
            keywords={"avgo_so": "four", "wmt_so": "Walmart"},
            sfx=[
                SfxTrigger(kind="riser", anchor="avgo_so", offset=-0.15, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="wmt_so", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [720, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Downside-Adjusted Score"),
                    _bar_breakdown(
                        y=356,
                        height=465,
                        dim_p=1.0,
                        stamp_p=0.0,
                        highlight_idx=-1,
                    ),
                    {
                        "id": "calc-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "formulaBox": "AVGO: (39 − 4) / 19 = {good:1.84}",
                            "lines": [
                                {"text": "WMT: (23 − 4) / 12 = {alt:1.58}", "bold": True, "size": 34},
                                {"text": "1.84 beats 1.58 on true risk", "tone": "gold", "size": 30},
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
                "So buy Broadcom! "
                "Real risk is losing money, never making too much of it."
            ),
            pause_after=1.15,
            keywords={"buy": "buy"},
            sfx=[
                SfxTrigger(kind="chime", anchor="buy", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _bar_breakdown(
                        y=198,
                        height=445,
                        dim_p=1.0,
                        stamp_p=0.0,
                        highlight_idx=-1,
                    ),
                    {
                        "id": "verdict-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "BUY",
                            "rightLabel": "DON'T BUY",
                            "x": 140,
                            "y": 690,
                            "width": 800,
                            "failedSide": "right",
                            "stampText": "FAILED",
                            "stampP": 1.0,
                            "winnerSide": "left",
                            "inPause": False,
                        },
                    },
                    {
                        "id": "verdict-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "FINAL VERDICT",
                            "lines": [
                                {"text": "{good:BUY BROADCOM} · {gold:So = 1.84}", "bold": True, "size": 36},
                                {"text": "Real risk is losing money, not upside.", "size": 29},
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
                "Now, suppose a fund returns twenty-four percent, "
                "with four percent risk-free and ten percent downside volatility. "
                "What is its Sortino ratio? Comment your answer."
            ),
            pause_after=0.35,
            keywords={"fund": "fund"},
            sfx=[
                SfxTrigger(kind="pop", anchor="fund", offset=0.0, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [620, 560],
                },
                "blocks": [
                    _concept_header("Finance class #02"),
                    {
                        "id": "sortino-bars",
                        "type": "bar_breakdown",
                        "props": {
                            "bars": _BROADCOM_BARS,
                            "highlightIdx": -1,
                            "x": 60,
                            "y": 356,
                            "width": 960,
                            "height": 465,
                            "dimPositiveP": {"from": 0.0, "to": 1.0, "start": 0.2, "dur": 1.0},
                            "stampText": "SORTINO?",
                            "stampP": {"from": 0.0, "to": 1.0, "start": 0.35, "dur": 0.55},
                        },
                    },
                    {
                        "id": "outro-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "YOUR TURN",
                            "lines": [
                                {"text": "Return {good:24%} · rf 4% · Down σ {warn:10%}", "bold": True, "size": 31},
                                {"text": "What is the {gold:Sortino Ratio}? Comment!", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
