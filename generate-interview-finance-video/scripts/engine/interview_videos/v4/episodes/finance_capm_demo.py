"""Flagship Finance Episode #01: CAPM & Alpha — Do You Buy This Stock?"""

from __future__ import annotations

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_STOCK_SERIES = [100.0, 102.4, 101.1, 105.8, 104.2, 109.0, 107.6, 112.0]
_MARKET_SERIES = [100.0, 101.5, 102.2, 103.8, 105.1, 106.9, 108.4, 110.0]


def _hook_header() -> dict:
    return {
        "id": "finance-hook",
        "type": "finance_hook",
        "props": {
            "kicker": "CLASSIC INTERVIEW QUESTION",
            "setupLine": "This stock beats the market.",
            "questionLine": "Do you {good:buy} it?",
            "y": 192,
            "x": 60,
            "width": 960,
        },
    }


def _line_chart(*, animate: bool = False) -> dict:
    props: dict = {
        "title": "1-Year Return vs. Market",
        "baseline": 100,
        "yLabels": [
            {"value": 100, "label": "0%"},
            {"value": 110, "label": "+10%"},
            {"value": 112, "label": "+12%"},
        ],
        "series": [
            {
                "name": "stock",
                "endLabel": "+12%",
                "tone": "gold",
                "values": _STOCK_SERIES,
                "strokeWidth": 5.0,
            },
            {
                "name": "market",
                "endLabel": "+10%",
                "tone": "alt",
                "values": _MARKET_SERIES,
                "strokeWidth": 4.2,
            },
        ],
        "calloutBox": {
            "lines": [
                "stock {gold:β = 1.5}",
                "risk-free {muted:4%}",
            ]
        },
        "x": 60,
        "y": 402,
        "width": 960,
        "height": 460,
    }
    if animate:
        props["drawStart"] = 0.2
        props["drawDur"] = 4.0
    else:
        props["drawP"] = 1.0
    return {
        "id": "capm-line-chart",
        "type": "glow_line_chart",
        "props": props,
    }


def _concept_header(subtitle: str = "") -> dict:
    return {
        "id": "concept-header",
        "type": "concept_header",
        "props": {
            "prefix": "the",
            "keyword": "CAPM",
            "subtitle": subtitle,
            "y": 200,
            "x": 60,
            "width": 960,
        },
    }


def _sml_chart(*, y: int = 356, height: int = 465, draw_props: dict | None = None) -> dict:
    props: dict = {
        "rf": 4,
        "marketBeta": 1.0,
        "marketReturn": 10,
        "stockBeta": 1.5,
        "stockReturn": 12,
        "requiredReturn": 13,
        "alphaLabel": "α -1%",
        "x": 60,
        "y": y,
        "width": 960,
        "height": height,
    }
    if draw_props:
        props.update(draw_props)
    return {
        "id": "capm-sml",
        "type": "sml_chart",
        "props": props,
    }


EPISODE = EpisodeSpec(
    slug="finance_capm_demo",
    track="finance",
    title="CAPM & Alpha: Do You Buy This Stock?",
    badge="Finance class #01",
    has_host=True,
    host_persona="finance",
    payload={
        "rf": 4.0,
        "rm": 10.0,
        "beta": 1.5,
        "stock_return": 12.0,
        "required_return": 13.0,
        "alpha": -1.0,
        "decision": "DON'T BUY",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 610],
        },
        "cover_blocks": [
            _hook_header(),
            _line_chart(animate=False),
            {
                "id": "capm-decision",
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
        "hook": "This stock beats the market. Do you buy it?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Morgan Stanley says that if you can't solve this CAPM question, "
                "you don't have a place with us. "
                "A stock returns twelve percent, the market returns ten, "
                "risk-free is four percent, and beta is one point five."
            ),
            pause_after=0.35,
            keywords={"twelve": "twelve", "beta": "beta"},
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="beta", offset=0.0, gain_db=-11.0),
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
            text="It beats the market by two percent. Do you buy it?",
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
                        "id": "capm-decision",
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
            pause_after=2.6,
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
                        "id": "capm-decision",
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
                "Most say buy, because twelve beats ten. "
                "Instant fail. Raw return ignores the market risk you take."
            ),
            pause_after=0.50,
            keywords={"fail": "fail"},
            sfx=[
                SfxTrigger(kind="stamp", anchor="fail", offset=0.0, gain_db=-7.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [560, 1090],
                },
                "blocks": [
                    _hook_header(),
                    _line_chart(animate=False),
                    {
                        "id": "capm-decision",
                        "type": "binary_decision",
                        "props": {
                            "leftLabel": "BUY",
                            "rightLabel": "DON'T BUY",
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "failedSide": "left",
                            "stampText": "FAILED",
                            "stampBeat": "fail",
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
                "Use the Capital Asset Pricing Model. "
                "Required return equals four percent risk-free, "
                "plus beta times the market premium: ten minus four, or six percent."
            ),
            pause_after=0.45,
            keywords={
                "required": "required",
                "risk_free": "four",
                "market": "ten",
                "premium": "six",
                "beta": "beta",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="required", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="risk_free", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="beta", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="market", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="premium", offset=0.0, gain_db=-11.0),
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
                        "id": "capm-formula",
                        "type": "formula_pills",
                        "props": {
                            "formulaHtml": "{good:E(R)} = r_f + {gold:β} × ({alt:R_m} − r_f)",
                            "x": 60,
                            "y": 324,
                            "width": 960,
                            "initialRevealCount": 0,
                            "revealBeats": [
                                "required",
                                "risk_free",
                                "beta",
                                "market",
                                "premium",
                            ],
                            "rows": [
                                {"pill": "E(R)", "label": "Required return", "value": "?", "tone": "good"},
                                {"pill": "rf", "label": "Risk-free rate", "value": "4%", "tone": "cream"},
                                {"pill": "β", "label": "Stock sensitivity to market", "value": "1.5", "tone": "gold"},
                                {"pill": "Rm", "label": "Market return", "value": "10%", "tone": "alt"},
                                {"pill": "Rm − rf", "label": "Market risk premium", "value": "6%", "tone": "alt"},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="sml_line",
            scene="sml_line",
            style="explain",
            text=(
                "Plot beta against return to get the Security Market Line. "
                "Zero risk pays four, market beta one pays ten, "
                "and our stock sits at beta one point five."
            ),
            pause_after=0.45,
            keywords={"line": "line", "five": "five"},
            sfx=[
                SfxTrigger(kind="draw", anchor="line", offset=0.0, gain_db=-9.5),
                SfxTrigger(kind="pop", anchor="five", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [640, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Security Market Line"),
                    _sml_chart(
                        y=356,
                        height=465,
                        draw_props={
                            "drawBeat": "line",
                            "drawDur": 1.4,
                            "revealAlphaP": 0.0,
                        },
                    ),
                    {
                        "id": "sml-table",
                        "type": "compact_table",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "columns": ["Asset", "Beta (β)", "Return"],
                            "rows": [
                                ["Risk-free", "0.0", "4%"],
                                ["Market", "1.0", "{alt:10%}"],
                                {"cells": ["Stock", "{gold:1.5}", "{gold:12%}"], "highlight": True},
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
                "Four, plus one point five times six, equals thirteen percent required. "
                "This stock pays twelve, leaving negative one percent alpha."
            ),
            pause_after=0.55,
            keywords={"thirteen": "thirteen", "alpha": "alpha"},
            sfx=[
                SfxTrigger(kind="riser", anchor="thirteen", offset=-0.15, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="alpha", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [740, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Risk-Adjusted Fair Return"),
                    _sml_chart(
                        y=356,
                        height=465,
                        draw_props={
                            "drawP": 1.0,
                            "alphaBeat": "alpha",
                            "alphaDur": 0.45,
                        },
                    ),
                    {
                        "id": "calc-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "formulaBox": "4% + 1.5 × 6% = {gold:13%}",
                            "lines": [
                                {"text": "alpha = 12% − 13% = {warn:-1%}", "bold": True, "size": 36},
                                {"text": "1.5× risk, not paid for it", "tone": "muted", "size": 30},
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
                "So don't buy. "
                "You take fifty percent more market risk than the index, "
                "and get underpaid by one percent."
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
                    _sml_chart(
                        y=198,
                        height=445,
                        draw_props={
                            "drawP": 1.0,
                            "revealAlphaP": 1.0,
                        },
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
                            "failedSide": "left",
                            "stampText": "FAILED",
                            "stampP": 1.0,
                            "winnerSide": "right",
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
                                {"text": "{warn:DON'T BUY} · {gold:α = -1%}", "bold": True, "size": 38},
                                {"text": "Beats raw return, fails on risk.", "size": 30},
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
                "Now, suppose beta drops to zero point five, "
                "and the stock returns eight percent. "
                "Would you buy it now? Comment your answer."
            ),
            pause_after=0.35,
            keywords={"drops": "drops"},
            sfx=[
                SfxTrigger(kind="pop", anchor="drops", offset=0.0, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [620, 560],
                },
                "blocks": [
                    _concept_header("Finance class #01"),
                    _sml_chart(
                        y=356,
                        height=465,
                        draw_props={
                            "drawP": 1.0,
                            "revealAlphaP": 1.0,
                            "stockBeta": {"from": 1.5, "to": 0.5, "start": 0.2, "dur": 1.1},
                            "stockReturn": {"from": 12.0, "to": 8.0, "start": 0.2, "dur": 1.1},
                            "requiredReturn": {"from": 13.0, "to": 7.0, "start": 0.2, "dur": 1.1},
                            "alphaLabel": "α = ?",
                        },
                    ),
                    {
                        "id": "outro-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "YOUR TURN",
                            "lines": [
                                {"text": "Now {gold:β = 0.5} · Return = {good:8%}", "bold": True, "size": 34},
                                {"text": "Would you {good:buy} it now? Comment!", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
