"""Flagship Finance Episode #05: Put-Call Parity & Risk-Free Arbitrage."""

from __future__ import annotations

from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger
from interview_videos.v4.verify import verify_put_call_parity

_CARDS_MYSTERY = [
    {"label": "Stock", "sublabel": "Spot S", "value": "?", "tone": "gold", "isMystery": True},
    {"label": "Call", "sublabel": "1-Yr Call", "value": "?", "tone": "good", "isMystery": True},
    {"label": "Put", "sublabel": "1-Yr Put", "value": "?", "tone": "warn", "isMystery": True},
]

_CARDS_SETUP = [
    {"label": "Stock", "sublabel": "Spot S", "value": "$100", "tone": "gold"},
    {"label": "Call", "sublabel": "Strike $100", "value": "$14", "tone": "good"},
    {"label": "Put", "sublabel": "Strike $100", "value": "$9", "tone": "warn"},
]

_CARDS_OUTRO_MORPH = [
    {
        "label": "Stock",
        "sublabel": "Spot S",
        "value": "$100",
        "toValue": "$105",
        "tone": "gold",
        "morphBeat": "stock_105",
        "morphDur": 0.75,
    },
    {
        "label": "Strike",
        "sublabel": "Exercise K",
        "value": "$100",
        "toValue": "$100",
        "tone": "alt",
        "morphBeat": "strike_100",
        "morphDur": 0.65,
    },
    {
        "label": "Call",
        "sublabel": "1-Yr Call",
        "value": "$14",
        "toValue": "$8",
        "tone": "good",
        "morphBeat": "call_8",
        "morphDur": 0.75,
    },
    {
        "label": "Put",
        "sublabel": "Fair Price",
        "value": "$9",
        "toValue": "?",
        "toMystery": True,
        "tone": "warn",
        "morphBeat": "put_cost",
        "morphDur": 0.80,
    },
]


def _hook_header(
    *,
    setup_line: str = "Stock $100 · Strike $100 · Call $14 · Put $9",
    question_line: str = "Is there {gold:free money}?",
    setup_beat: str | None = None,
    question_beat: str | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "kicker": "GOLDMAN SACHS INTERVIEW",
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
    prefix: str = "Put-Call",
    keyword: str = "Parity",
    subtitle: str = "",
) -> dict[str, Any]:
    return {
        "id": "concept-header",
        "type": "concept_header",
        "props": {
            "prefix": prefix,
            "keyword": keyword,
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _price_cards(
    *,
    block_id: str = "pcp-price-cards",
    cards: list[dict[str, Any]],
    reveal_beats: list[str | None] | None = None,
    subtitle: str = "Strike $100 · Same expiry · Rates = 0%",
    quiz_prompt: str = "",
    y: int = 430,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "cards": cards,
        "subtitle": subtitle,
        "x": 64,
        "y": y,
        "width": 952,
    }
    if reveal_beats is not None:
        props["revealBeats"] = reveal_beats
    if quiz_prompt:
        props["quizPrompt"] = quiz_prompt
    return {
        "id": block_id,
        "type": "price_cards",
        "props": props,
    }


def _binary_decision(
    *,
    block_id: str = "pcp-decision",
    x: int = 400,
    y: int = 970,
    width: int = 610,
    in_pause: bool | None = False,
    pause_text: str = "Pause & spot the arb",
    pause_seconds: int = 3,
    failed_side: str | None = None,
    stamp_beat: str | None = None,
    winner_side: str | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "leftLabel": "Yes, free money",
        "rightLabel": "No arbitrage",
        "leftTone": "good",
        "rightTone": "warn",
        "x": x,
        "y": y,
        "width": width,
        "pauseText": pause_text,
        "pauseSeconds": pause_seconds,
    }
    if in_pause is not None:
        props["inPause"] = in_pause
    if failed_side is not None:
        props["failedSide"] = failed_side
        props["stampText"] = "FAILED"
    if stamp_beat is not None:
        props["stampBeat"] = stamp_beat
    if winner_side is not None:
        props["winnerSide"] = winner_side
    return {
        "id": block_id,
        "type": "binary_decision",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify put-call parity arbitrage (+$5) and the outro fair-put twist ($3)."""
    data = EPISODE.payload if payload is None else payload

    stock = int(data["stock"])
    strike = int(data["strike"])
    call = int(data["call"])
    put = int(data["put"])
    rate = float(data["rate"])

    assert stock == 100 and strike == 100 and call == 14 and put == 9
    assert abs(rate) < 1e-12, f"Expected 0% risk-free rate, got {rate}"

    arb = verify_put_call_parity(stock=stock, strike=strike, call=call, put=put)
    assert arb == 5 and arb == int(data["arbitrage_profit"]), (
        f"Expected locked arbitrage +$5, got {arb}"
    )

    outro_stock = int(data["outro_stock"])
    outro_strike = int(data["outro_strike"])
    outro_call = int(data["outro_call"])
    outro_rate = float(data["outro_rate"])

    assert outro_stock == 105 and outro_strike == 100 and outro_call == 8
    assert abs(outro_rate) < 1e-12, f"Expected 0% outro rate, got {outro_rate}"

    outro_fair_put = outro_call - (outro_stock - outro_strike)
    assert outro_fair_put == 3 and outro_fair_put == int(data["outro_fair_put"]), (
        f"Expected outro fair put $3, got {outro_fair_put}"
    )
    outro_arb = verify_put_call_parity(
        stock=outro_stock,
        strike=outro_strike,
        call=outro_call,
        put=outro_fair_put,
    )
    assert outro_arb == 0, f"Expected zero arbitrage at fair put $3, got {outro_arb}"

    return {
        "stock": stock,
        "strike": strike,
        "call": call,
        "put": put,
        "rate": rate,
        "arbitrage_profit": arb,
        "outro_stock": outro_stock,
        "outro_strike": outro_strike,
        "outro_call": outro_call,
        "outro_fair_put": outro_fair_put,
        "outro_arbitrage_at_fair_put": outro_arb,
        "answer": f"+${arb}",
    }


EPISODE = EpisodeSpec(
    slug="finance_put_call_parity_demo",
    track="finance",
    title="Put-Call Parity & Free Money Arbitrage",
    badge="Finance class #05",
    has_host=True,
    host_persona="finance",
    payload={
        "stock": 100,
        "strike": 100,
        "call": 14,
        "put": 9,
        "rate": 0.0,
        "arbitrage_profit": 5,
        "outro_stock": 105,
        "outro_strike": 100,
        "outro_call": 8,
        "outro_rate": 0.0,
        "outro_fair_put": 3,
        "answer": "+$5",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 560],
        },
        "cover_blocks": [
            _hook_header(),
            _price_cards(
                cards=_CARDS_SETUP,
                reveal_beats=[None, None, None],
            ),
            _binary_decision(in_pause=False),
        ],
    },
    cover={
        "hook": "Stock $100, Call $14, Put $9. Is there free money?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Goldman Sachs says that if you can solve this options pricing trap, "
                "you can work with us."
            ),
            pause_after=0.35,
            keywords={
                "options": "options pricing",
                "trap": "pricing trap",
                "work": "work with us",
            },
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="options", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 580],
                },
                "blocks": [
                    _hook_header(
                        setup_line="One stock. Two options. Same expiry.",
                        question_line="Spot the {gold:pricing trap}?",
                        question_beat="options",
                    ),
                    _price_cards(
                        block_id="pcp-hook-cards",
                        cards=_CARDS_MYSTERY,
                        reveal_beats=[None, "options", "work"],
                        subtitle="Same strike · Same expiry · Rates = 0%",
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text=(
                "A stock is one hundred dollars, with a one-hundred strike. "
                "The call is fourteen, and the put is nine. "
                "With zero rates, is there free money?"
            ),
            pause_after=1.05,
            keywords={
                "stock": "one hundred dollars",
                "call": "call is fourteen",
                "put": "put is nine",
                "free_money": "free money",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="stock", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="call", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="put", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="free_money", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _hook_header(
                        setup_beat="stock",
                        question_beat="free_money",
                    ),
                    _price_cards(
                        cards=_CARDS_SETUP,
                        reveal_beats=["stock", "call", "put"],
                    ),
                    _binary_decision(in_pause=False),
                ],
            },
        ),
        CueSpec(
            id="pause_cta",
            scene="question",
            style="explain",
            text="Pause, and check the numbers.",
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
                    _price_cards(
                        cards=_CARDS_SETUP,
                        reveal_beats=[None, None, None],
                    ),
                    _binary_decision(
                        in_pause=None,
                        pause_text="Pause & spot the arb",
                        pause_seconds=3,
                    ),
                ],
            },
        ),
        CueSpec(
            id="trap",
            scene="trap",
            style="twist",
            text=(
                "Most candidates say no arbitrage, claiming you must predict "
                "if the stock goes up or down. That fails completely."
            ),
            pause_after=0.45,
            keywords={
                "predict": "must predict",
                "fail": "That fails",
            },
            sfx=[
                SfxTrigger(kind="stamp", anchor="fail", offset=0.0, gain_db=-7.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [855, 1030],
                },
                "blocks": [
                    _hook_header(),
                    _price_cards(
                        cards=_CARDS_SETUP,
                        reveal_beats=[None, None, None],
                        subtitle="No crystal ball needed · direction cancels out",
                    ),
                    _binary_decision(
                        in_pause=False,
                        failed_side="right",
                        stamp_beat="fail",
                    ),
                ],
            },
        ),
        CueSpec(
            id="concept",
            scene="concept",
            style="explain",
            text=(
                "Use put-call parity. With zero rates, "
                "a call minus a put must equal the stock minus the strike."
            ),
            pause_after=0.45,
            keywords={
                "parity": "put-call parity",
                "call_put": "call minus",
                "stock_strike": "stock minus",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="call_put", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="stock_strike", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _concept_header("Put-Call", "Parity", "No-arbitrage options law (r = 0%)"),
                    {
                        "id": "pcp-formula",
                        "type": "formula_pills",
                        "props": {
                            "formulaHtml": "{good:C} − {warn:P} = {gold:S} − {alt:K}",
                            "x": 64,
                            "y": 380,
                            "width": 952,
                            "revealBeats": ["parity", "call_put", "stock_strike"],
                            "rows": [
                                {
                                    "pill": "C − P",
                                    "label": "Call minus Put (market prices)",
                                    "value": "$14 − $9 = $5",
                                    "tone": "good",
                                },
                                {
                                    "pill": "S − K",
                                    "label": "Stock minus Strike (forward value)",
                                    "value": "$100 − $100 = $0",
                                    "tone": "gold",
                                },
                                {
                                    "pill": "Gap",
                                    "label": "Parity breaks by $5 today",
                                    "value": "+$5 arb",
                                    "tone": "warn",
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
                "Buy a call for upside, and sell a put for downside. "
                "Merge them, and you get the exact stock minus strike line."
            ),
            pause_after=0.45,
            keywords={
                "buy_call": "Buy a call",
                "sell_put": "sell a put",
                "merge": "Merge them",
                "straight_line": "stock minus strike",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="buy_call", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="riser", anchor="merge", offset=-0.10, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="straight_line", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [640, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Payoff", "Synthesis", "Buy Call + Sell Put = Synthetic Stock"),
                    {
                        "id": "pcp-payoff-merge",
                        "type": "payoff_chart",
                        "props": {
                            "title": "Expiry Payoff Diagram (Strike K = $100)",
                            "mode": "merged",
                            "strike": 100,
                            "callLabel": "Buy Call",
                            "putLabel": "Sell Put",
                            "mergedLabel": "S − K",
                            "drawP": {"from": 0.0, "to": 1.0, "beat": "buy_call", "dur": 0.75},
                            "mergeP": {"from": 0.0, "to": 1.0, "beat": "merge", "dur": 0.90},
                            "showConfetti": True,
                            "confettiP": {"from": 0.0, "to": 1.0, "beat": "straight_line", "dur": 0.85},
                            "x": 64,
                            "y": 356,
                            "width": 952,
                            "height": 475,
                        },
                    },
                    {
                        "id": "proof-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 405,
                            "y": 965,
                            "width": 605,
                            "badge": "PAYOFF IDENTITY",
                            "revealBeats": ["sell_put", "straight_line"],
                            "lines": [
                                {"text": "{good:Buy Call} + {warn:Sell Put}", "bold": True, "size": 34},
                                {"text": "= {gold:S − K} at every expiry price.", "size": 30},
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
                "Call minus put is five, not zero. "
                "Sell the fourteen-dollar call, buy the nine-dollar put, "
                "buy the stock, and borrow one hundred. Everything cancels at expiry."
            ),
            pause_after=0.45,
            keywords={
                "sell_call": "fourteen-dollar call",
                "buy_put": "nine-dollar put",
                "buy_stock": "buy the stock",
                "borrow": "borrow one hundred",
                "cancels": "Everything cancels",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="sell_call", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="buy_put", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="buy_stock", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="borrow", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="cancels", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [700, 1215],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("Arbitrage", "Lock-In", "Sell overpriced Call · Replicate with Stock + Put"),
                    {
                        "id": "pcp-payoff-merge",
                        "type": "payoff_chart",
                        "props": {
                            "title": "Expiry Payoff Cancels to $0 Everywhere",
                            "mode": "merged",
                            "strike": 100,
                            "callLabel": "Buy Call",
                            "putLabel": "Sell Put",
                            "mergedLabel": "S − K",
                            "drawP": 1.0,
                            "mergeP": 1.0,
                            "showConfetti": False,
                            "confettiP": 0.0,
                            "x": 64,
                            "y": 356,
                            "width": 952,
                            "height": 465,
                        },
                    },
                    {
                        "id": "arb-table",
                        "type": "compact_table",
                        "props": {
                            "x": 405,
                            "y": 950,
                            "width": 605,
                            "columns": ["Arbitrage Leg", "Today", "Expiry"],
                            "revealBeats": ["sell_call", "buy_put", "buy_stock", "borrow", "cancels"],
                            "rows": [
                                ["Sell $100 Call", "{good:+$14}", "-max(S-100,0)"],
                                ["Buy $100 Put", "{warn:-$9}", "+max(100-S,0)"],
                                ["Buy Stock", "{warn:-$100}", "+S"],
                                ["Borrow $100", "{alt:+$100}", "-$100"],
                                {"cells": ["Net Cash Flow", "{gold:+$5}", "{good:$0}"], "highlight": True},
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
            text="Yes, free money. You lock in five dollars risk-free at expiry.",
            pause_after=0.90,
            keywords={
                "free_money": "free money",
                "five_dollars": "five dollars risk-free",
            },
            sfx=[
                SfxTrigger(kind="chime", anchor="five_dollars", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1080],
                },
                "blocks": [
                    {
                        "id": "pcp-payoff-verdict",
                        "type": "payoff_chart",
                        "props": {
                            "title": "Risk-Free Arbitrage Locked In",
                            "mode": "merged",
                            "strike": 100,
                            "callLabel": "Buy Call",
                            "putLabel": "Sell Put",
                            "mergedLabel": "S − K",
                            "drawP": 1.0,
                            "mergeP": 1.0,
                            "showConfetti": True,
                            "confettiP": {"from": 0.0, "to": 1.0, "beat": "five_dollars", "dur": 0.90},
                            "x": 64,
                            "y": 198,
                            "width": 952,
                            "height": 445,
                        },
                    },
                    _binary_decision(
                        block_id="verdict-decision",
                        x=140,
                        y=690,
                        width=800,
                        in_pause=False,
                        winner_side="left",
                    ),
                    {
                        "id": "verdict-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "FINAL VERDICT",
                            "revealBeats": ["free_money", "five_dollars"],
                            "lines": [
                                {"text": "{good:+$5 Risk-Free Profit ✓}", "bold": True, "size": 36},
                                {"text": "Zero exposure at every expiry price.", "size": 29},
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
                "Now flip the numbers. Stock is one hundred five, strike is one hundred, "
                "and the call is eight dollars. What must the put cost to stop free money? "
                "Drop your answer below."
            ),
            pause_after=0.35,
            keywords={
                "stock_105": "one hundred five",
                "strike_100": "strike is one hundred",
                "call_8": "eight dollars",
                "put_cost": "put cost",
            },
            sfx=[
                SfxTrigger(kind="whoosh", anchor="stock_105", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="call_8", offset=0.0, gain_db=-11.0),
                SfxTrigger(kind="pop", anchor="put_cost", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [860, 520],
                },
                "blocks": [
                    _concept_header("Put-Call", "Parity", "Finance class #05"),
                    _price_cards(
                        block_id="pcp-outro-cards",
                        cards=_CARDS_OUTRO_MORPH,
                        reveal_beats=[None, None, None, None],
                        subtitle="Same expiry · Risk-free rate = 0%",
                        quiz_prompt="Your turn · Drop the fair put price below ↓",
                        y=380,
                    ),
                    {
                        "id": "outro-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "YOUR TURN",
                            "revealBeats": ["stock_105", "put_cost"],
                            "formulaBox": "{good:C} − {warn:P} = {gold:S} − {alt:K}",
                            "lines": [
                                {"text": "S = {gold:$105} · K = {alt:$100} · C = {good:$8}", "bold": True, "size": 30},
                                {"text": "What fair {warn:Put} stops free money?", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the Put-Call Parity flagship Finance episode."""
    return EPISODE
