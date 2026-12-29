"""Flagship Finance Episode #03: Enterprise Value vs. Equity Value."""

from __future__ import annotations

from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_BRIDGE_STEPS_MYSTERY = [
    {"label": "Equity Value", "value": 800, "kind": "base", "display": "$800M", "tone": "alt"},
    {"label": "Total Debt", "value": 300, "kind": "add", "display": "+$300M", "tone": "warn"},
    {"label": "Less: Cash", "value": 150, "kind": "sub", "display": "-$150M", "tone": "good"},
    {"label": "Enterprise Value", "value": 950, "kind": "total", "display": "?", "tone": "gold"},
]

_BRIDGE_STEPS_SOLVED = [
    {"label": "Equity Value", "value": 800, "kind": "base", "display": "$800M", "tone": "alt"},
    {"label": "Total Debt", "value": 300, "kind": "add", "display": "+$300M", "tone": "warn"},
    {"label": "Less: Cash", "value": 150, "kind": "sub", "display": "-$150M", "tone": "good"},
    {"label": "Enterprise Value", "value": 950, "kind": "total", "display": "=$950M", "tone": "gold"},
]

_CHOICES = ["$1,100M", "$950M", "$1,250M"]


def _hook_header() -> dict:
    return {
        "id": "finance-hook",
        "type": "finance_hook",
        "props": {
            "kicker": "CLASSIC INTERVIEW QUESTION",
            "setupLine": "Equity $800M. Debt $300M. Cash $150M.",
            "questionLine": "What's the {gold:real price}?",
            "y": 192,
            "x": 60,
            "width": 960,
        },
    }


def _concept_header(prefix: str = "Enterprise", keyword: str = "Value", subtitle: str = "") -> dict:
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


def _waterfall(
    *,
    solved: bool = False,
    y: int = 402,
    height: int = 460,
    reveal_count: int | dict | None = 4,
    reveal_beats: list[str] | None = None,
    shock_step: dict | None = None,
    shock_p: float | dict | None = None,
    title: str = "Takeover Price Bridge ($M)",
) -> dict:
    props: dict[str, Any] = {
        "title": title,
        "steps": _BRIDGE_STEPS_SOLVED if solved else _BRIDGE_STEPS_MYSTERY,
        "x": 60,
        "y": y,
        "width": 960,
        "height": height,
    }
    if reveal_beats is not None:
        props["initialRevealCount"] = 1
        props["revealBeats"] = reveal_beats
    elif reveal_count is not None:
        props["revealCount"] = reveal_count
    if shock_step is not None:
        props["shockStep"] = shock_step
    if shock_p is not None:
        props["shockP"] = shock_p
    return {
        "id": "ev-waterfall",
        "type": "waterfall_bridge",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify Enterprise Value bridge math and the debt-funded cash shock invariance."""
    data = EPISODE.payload if payload is None else payload

    equity = int(data["equity"])
    debt = int(data["debt"])
    cash = int(data["cash"])
    shock = int(data.get("debt_cash_shock_amount", 200))

    ev = equity + debt - cash
    assert ev == 950, f"Expected equity + debt - cash == 950, got {ev}"
    assert ev == int(data["ev"]), f"Payload ev {data['ev']} != computed {ev}"

    shocked_ev = equity + (debt + shock) - (cash + shock)
    debt_cash_shock_ev_delta = shocked_ev - ev
    assert debt_cash_shock_ev_delta == 0, (
        f"Expected debt_cash_shock_ev_delta == 0, got {debt_cash_shock_ev_delta}"
    )
    assert debt_cash_shock_ev_delta == int(data["debt_cash_shock_ev_delta"]), (
        f"Payload debt_cash_shock_ev_delta {data['debt_cash_shock_ev_delta']} != 0"
    )

    choices = list(data["choices"])
    correct_index = int(data["correct_index"])
    assert choices[correct_index] == "$950M", (
        f"Expected choices[{correct_index}] == '$950M', got {choices[correct_index]!r}"
    )

    return {
        "equity": equity,
        "debt": debt,
        "cash": cash,
        "ev": ev,
        "debt_cash_shock_ev_delta": debt_cash_shock_ev_delta,
        "answer": f"${ev}M",
    }


EPISODE = EpisodeSpec(
    slug="finance_ev_bridge_demo",
    track="finance",
    title="Enterprise Value vs. Equity Value",
    badge="Finance class #03",
    has_host=True,
    host_persona="finance",
    payload={
        "equity": 800,
        "debt": 300,
        "cash": 150,
        "ev": 950,
        "naive_no_cash": 1100,
        "naive_add_all": 1250,
        "debt_cash_shock_amount": 200,
        "debt_cash_shock_ev_delta": 0,
        "choices": _CHOICES,
        "correct_index": 1,
        "answer": "$950M",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 610],
        },
        "cover_blocks": [
            _hook_header(),
            _waterfall(solved=False, reveal_count=4),
            {
                "id": "ev-choices",
                "type": "choice_pills",
                "props": {
                    "options": _CHOICES,
                    "x": 415,
                    "y": 1030,
                    "width": 590,
                    "inPause": False,
                    "showAnswer": False,
                },
            },
        ],
    },
    cover={
        "hook": "Equity $800M. Debt $300M. Cash $150M. What's the real price?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Goldman Sachs says that if you can't solve this Enterprise Value question, "
                "you don't have a place with us."
            ),
            pause_after=0.35,
            keywords={"enterprise": "Enterprise", "place": "place"},
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="enterprise", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [580, 590],
                },
                "blocks": [
                    _hook_header(),
                    _waterfall(
                        solved=False,
                        reveal_count={
                            "from": 1,
                            "to": 4,
                            "start": 0.15,
                            "dur": 2.6,
                            "linear": True,
                            "round": True,
                        },
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text=(
                "A company has eight hundred million equity, three hundred million debt, "
                "and one fifty million cash. What is the true takeover price?"
            ),
            pause_after=1.05,
            keywords={"price": "price"},
            sfx=[
                SfxTrigger(kind="pop", anchor="price", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _hook_header(),
                    _waterfall(solved=False, reveal_count=4),
                    {
                        "id": "ev-choices",
                        "type": "choice_pills",
                        "props": {
                            "options": _CHOICES,
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "inPause": False,
                            "showAnswer": False,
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
                    _waterfall(solved=False, reveal_count=4),
                    {
                        "id": "ev-choices",
                        "type": "choice_pills",
                        "props": {
                            "options": _CHOICES,
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "pauseText": "Pause & give it a try",
                            "pauseSeconds": 3,
                            "showAnswer": False,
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
                "Most candidates add everything up, saying twelve fifty million, "
                "or skip cash for eleven hundred. "
                "Both fail, because cash already sits in the bank."
            ),
            pause_after=0.50,
            keywords={"fail": "fail", "cash": "cash"},
            sfx=[
                SfxTrigger(kind="stamp", anchor="fail", offset=0.0, gain_db=-7.5),
                SfxTrigger(kind="pop", anchor="cash", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [740, 580],
                },
                "blocks": [
                    _hook_header(),
                    _waterfall(solved=False, reveal_count=4),
                    {
                        "id": "trap-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "COMMON TRAP",
                            "lines": [
                                {"text": "{warn:$1,250M} and {warn:$1,100M} both fail!", "bold": True, "size": 34},
                                {"text": "Cash in the bank reduces your net cost.", "tone": "gold", "size": 30},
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
                "Use the Enterprise Value formula. "
                "Start with equity value, add total debt you inherit, "
                "then subtract the cash you get to keep."
            ),
            pause_after=0.45,
            keywords={
                "ev": "Enterprise",
                "equity": "equity",
                "debt": "debt",
                "cash": "cash",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="ev", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="equity", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="debt", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="cash", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 620],
                },
                "blocks": [
                    _concept_header("Enterprise", "Value"),
                    {
                        "id": "ev-formula",
                        "type": "formula_pills",
                        "props": {
                            "formulaHtml": "{gold:EV} = {alt:Equity} + {warn:Debt} − {good:Cash}",
                            "x": 60,
                            "y": 324,
                            "width": 960,
                            "initialRevealCount": 0,
                            "revealBeats": ["ev", "equity", "debt", "cash"],
                            "rows": [
                                {"pill": "EV", "label": "True takeover price", "value": "?", "tone": "gold"},
                                {"pill": "Equity", "label": "Market cap you buy", "value": "$800M", "tone": "alt"},
                                {"pill": "+ Debt", "label": "Liabilities you assume", "value": "+$300M", "tone": "warn"},
                                {"pill": "− Cash", "label": "Cash you pocket", "value": "-$150M", "tone": "good"},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="bridge",
            scene="bridge",
            style="explain",
            text=(
                "Walk the bridge. "
                "Pay eight hundred for equity, assume three hundred in debt, "
                "then pocket one fifty in cash."
            ),
            pause_after=0.45,
            keywords={"equity": "eight", "debt": "three", "cash": "pocket"},
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="debt", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="cash", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [640, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Enterprise", "Value", "Takeover Price Bridge"),
                    _waterfall(
                        solved=True,
                        y=356,
                        height=465,
                        reveal_count={
                            "from": 1,
                            "to": 4,
                            "start": 0.25,
                            "dur": 2.9,
                            "linear": True,
                            "round": True,
                        },
                    ),
                    {
                        "id": "ev-table",
                        "type": "compact_table",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "columns": ["Component", "Effect", "Amount"],
                            "rows": [
                                ["Equity Value", "Pay", "{alt:$800M}"],
                                ["Total Debt", "Assume", "{warn:+$300M}"],
                                ["Cash", "Pocket", "{good:-$150M}"],
                                {"cells": ["Enterprise Value", "Net Cost", "{gold:$950M}"], "highlight": True},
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
                "Eight hundred plus three hundred, minus one fifty, "
                "equals nine hundred fifty million. "
                "Buying a hundred dollar wallet with twenty inside only costs you eighty."
            ),
            pause_after=0.50,
            keywords={"equals": "equals", "eighty": "eighty"},
            sfx=[
                SfxTrigger(kind="riser", anchor="equals", offset=-0.15, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="eighty", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [760, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Enterprise", "Value", "The Wallet Intuition"),
                    _waterfall(solved=True, y=356, height=465, reveal_count=4),
                    {
                        "id": "calc-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "formulaBox": "$800M + $300M − $150M = {good:$950M}",
                            "lines": [
                                {"text": "Buying a $100 wallet with $20 inside costs $80", "tone": "gold", "size": 30},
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
            text="The true takeover price is nine hundred fifty million dollars.",
            pause_after=0.90,
            keywords={"nine": "nine"},
            sfx=[
                SfxTrigger(kind="chime", anchor="nine", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _waterfall(solved=True, y=198, height=445, reveal_count=4),
                    {
                        "id": "verdict-choices",
                        "type": "choice_pills",
                        "props": {
                            "options": _CHOICES,
                            "x": 140,
                            "y": 690,
                            "width": 800,
                            "showAnswer": True,
                            "correctIndex": 1,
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
                                {"text": "{good:$950M ✓} · {gold:Enterprise Value}", "bold": True, "size": 36},
                                {"text": "Debt adds to cost; cash offsets it.", "size": 29},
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
                "Now, suppose the company borrows two hundred million in debt, "
                "and keeps it all as cash. "
                "How much does Enterprise Value change? Comment your answer."
            ),
            pause_after=0.35,
            keywords={"borrows": "borrows", "change": "change"},
            sfx=[
                SfxTrigger(kind="pop", anchor="borrows", offset=0.0, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [760, 440],
                },
                "blocks": [
                    _concept_header("Enterprise", "Value", "Finance class #03"),
                    _waterfall(
                        solved=True,
                        y=356,
                        height=465,
                        reveal_count=4,
                        shock_step={
                            "label": "+$200M Debt",
                            "deltaDisplay": "+$200M Cash",
                            "note": "Net EV Change = ?",
                            "tone": "gold",
                        },
                        shock_p={"from": 0, "to": 1, "start": 0.2, "dur": 1.1},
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
                                {"text": "Borrow {warn:+$200M Debt}, keep {good:+$200M Cash}", "bold": True, "size": 32},
                                {"text": "How much does {gold:EV} change? Comment!", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
