"""Flagship Finance Episode #04: $10 Depreciation Across the 3 Financial Statements."""

from __future__ import annotations

from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_CHOICES = ["-$10", "-$8", "+$2"]

_WATERFALL_STEPS_MYSTERY = [
    {"label": "Pre-Tax EBIT", "value": -10, "kind": "base", "display": "-$10", "tone": "warn"},
    {"label": "Tax Shield", "value": 2, "kind": "add", "display": "?", "tone": "alt"},
    {"label": "Net Income", "value": -8, "kind": "total", "display": "?", "tone": "warn"},
    {"label": "Add Depr.", "value": 10, "kind": "add", "display": "?", "tone": "good"},
    {"label": "Net Cash", "value": 2, "kind": "total", "display": "?", "tone": "gold"},
]

_WATERFALL_STEPS_SOLVED = [
    {"label": "Pre-Tax EBIT", "value": -10, "kind": "base", "display": "-$10", "tone": "warn"},
    {"label": "Tax Shield", "value": 2, "kind": "add", "display": "+$2", "tone": "alt"},
    {"label": "Net Income", "value": -8, "kind": "total", "display": "-$8", "tone": "warn"},
    {"label": "Add Depr.", "value": 10, "kind": "add", "display": "+$10", "tone": "good"},
    {"label": "Net Cash", "value": 2, "kind": "total", "display": "+$2", "tone": "gold"},
]

_WATERFALL_STEPS_OUTRO_MORPH = [
    {"label": "Pre-Tax EBIT", "value": -10, "kind": "base", "display": "-$10", "tone": "warn"},
    {
        "label": "Tax Shield",
        "value": 2,
        "toValue": 4,
        "kind": "add",
        "display": "+$2",
        "toDisplay": "+$4",
        "tone": "alt",
        "morphBeat": "forty",
        "morphDur": 0.85,
        "deltaTag": "40% tax",
    },
    {
        "label": "Net Income",
        "value": -8,
        "toValue": -6,
        "kind": "total",
        "display": "-$8",
        "toDisplay": "-$6",
        "tone": "warn",
        "morphBeat": "forty",
        "morphDur": 0.85,
        "deltaTag": "-$8 -> -$6",
    },
    {"label": "Add Depr.", "value": 10, "kind": "add", "display": "+$10", "tone": "good"},
    {
        "label": "Net Cash",
        "value": 2,
        "toValue": 4,
        "kind": "total",
        "display": "+$2",
        "toDisplay": "?",
        "tone": "gold",
        "morphBeat": "forty",
        "morphDur": 0.85,
        "deltaTag": "+$2 or +$4?",
    },
]


def _hook_header(
    *,
    setup_line: str = "Depreciation +$10 · Tax Rate 20%",
    question_line: str = "How does {gold:cash} change?",
    setup_beat: str | None = None,
    question_beat: str | None = None,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "kicker": "J.P. MORGAN INTERVIEW",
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
    prefix: str = "3-Statement",
    keyword: str = "Linkage",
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


def _waterfall(
    *,
    block_id: str = "depr-waterfall",
    steps: list[dict[str, Any]],
    reveal_beats: list[str | None],
    y: int = 420,
    height: int = 460,
    title: str = "Cash Flow Bridge ($)",
) -> dict[str, Any]:
    return {
        "id": block_id,
        "type": "waterfall_bridge",
        "props": {
            "title": title,
            "steps": steps,
            "revealBeats": reveal_beats,
            "x": 60,
            "y": y,
            "width": 960,
            "height": height,
        },
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify full 3-statement reconciliation at 20% and 40% tax rates."""
    data = EPISODE.payload if payload is None else payload

    depr = int(data["depreciation"])
    tax_rate = float(data["tax_rate"])
    outro_tax_rate = float(data["outro_tax_rate"])

    # Base case: 20% tax rate
    ebit = -depr
    tax_shield = round(depr * tax_rate)
    net_income = ebit + tax_shield
    cfo = net_income + depr
    cash_delta = cfo
    ppe_delta = -depr
    assets_delta = cash_delta + ppe_delta
    liabilities_delta = 0
    retained_earnings_delta = net_income
    liab_plus_equity_delta = liabilities_delta + retained_earnings_delta

    assert depr == 10, f"Expected depreciation == 10, got {depr}"
    assert abs(tax_rate - 0.20) < 1e-9, f"Expected tax_rate == 0.20, got {tax_rate}"
    assert ebit == -10 and ebit == int(data["ebit"])
    assert tax_shield == 2 and tax_shield == int(data["tax_shield"])
    assert net_income == -8 and net_income == int(data["net_income"])
    assert cfo == 2 and cfo == int(data["cfo"])
    assert cash_delta == 2 and cash_delta == int(data["cash_delta"])
    assert ppe_delta == -10 and ppe_delta == int(data["ppe_delta"])
    assert assets_delta == -8 and assets_delta == int(data["assets_delta"])
    assert retained_earnings_delta == -8 and retained_earnings_delta == int(
        data["retained_earnings_delta"]
    )
    assert assets_delta == liab_plus_equity_delta, (
        f"Balance sheet out of balance at 20% tax: Assets {assets_delta} != L+E {liab_plus_equity_delta}"
    )

    # Outro twist case: 40% tax rate
    assert abs(outro_tax_rate - 0.40) < 1e-9, (
        f"Expected outro_tax_rate == 0.40, got {outro_tax_rate}"
    )
    outro_tax_shield = round(depr * outro_tax_rate)
    outro_net_income = ebit + outro_tax_shield
    outro_cash_delta = outro_net_income + depr
    outro_assets_delta = outro_cash_delta + ppe_delta
    outro_equity_delta = outro_net_income

    assert outro_tax_shield == 4
    assert outro_net_income == -6 and outro_net_income == int(data["outro_net_income"])
    assert outro_cash_delta == 4 and outro_cash_delta == int(data["outro_cash_delta"])
    assert outro_assets_delta == -6 and outro_assets_delta == outro_equity_delta, (
        f"Balance sheet out of balance at 40% tax: Assets {outro_assets_delta} != Equity {outro_equity_delta}"
    )

    choices = list(data["choices"])
    correct_index = int(data["correct_index"])
    assert choices[correct_index] == "+$2", (
        f"Expected choices[{correct_index}] == '+$2', got {choices[correct_index]!r}"
    )

    return {
        "depreciation": depr,
        "tax_rate": tax_rate,
        "ebit": ebit,
        "tax_shield": tax_shield,
        "net_income": net_income,
        "cfo": cfo,
        "assets_delta": assets_delta,
        "equity_delta": retained_earnings_delta,
        "outro_tax_rate": outro_tax_rate,
        "outro_net_income": outro_net_income,
        "outro_cash_delta": outro_cash_delta,
        "outro_assets_delta": outro_assets_delta,
        "answer": f"+${cash_delta}",
    }


EPISODE = EpisodeSpec(
    slug="finance_depreciation_3stmt_demo",
    track="finance",
    title="$10 Depreciation Across the 3 Statements",
    badge="Finance class #04",
    has_host=True,
    host_persona="finance",
    payload={
        "depreciation": 10,
        "tax_rate": 0.20,
        "ebit": -10,
        "tax_shield": 2,
        "net_income": -8,
        "cfo": 2,
        "cash_delta": 2,
        "ppe_delta": -10,
        "assets_delta": -8,
        "liabilities_delta": 0,
        "retained_earnings_delta": -8,
        "outro_tax_rate": 0.40,
        "outro_net_income": -6,
        "outro_cash_delta": 4,
        "choices": _CHOICES,
        "correct_index": 2,
        "answer": "+$2",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [580, 610],
        },
        "cover_blocks": [
            _hook_header(),
            _waterfall(
                steps=_WATERFALL_STEPS_MYSTERY,
                reveal_beats=[None, None, None, None, None],
            ),
            {
                "id": "depr-choices",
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
        "hook": "Depreciation +$10 at 20% tax. How does cash change?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "J.P. Morgan says if you miss this three-statement question, "
                "you don't get the offer."
            ),
            pause_after=0.35,
            keywords={
                "three_stmt": "three-statement",
                "question": "question",
                "offer": "get the offer",
            },
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="three_stmt", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 620],
                },
                "blocks": [
                    _hook_header(
                        setup_line="Depreciation rises. All three statements move.",
                        question_line="What happens to {gold:cash}?",
                        setup_beat="three_stmt",
                        question_beat="offer",
                    ),
                    {
                        "id": "stmt-preview",
                        "type": "capital_stack",
                        "props": {
                            "title": "The 3 Financial Statements",
                            "x": 60,
                            "y": 430,
                            "width": 960,
                            "height": 455,
                            "revealBeats": ["three_stmt", "question", "offer"],
                            "activeColBeats": ["three_stmt", "question", "offer"],
                            "columns": [
                                {
                                    "title": "Income Stmt",
                                    "badge": "IS",
                                    "tone": "warn",
                                    "items": [
                                        {"label": "EBIT", "value": "?", "tone": "muted"},
                                        {"label": "Net Income", "value": "?", "tone": "muted"},
                                    ],
                                },
                                {
                                    "title": "Cash Flow",
                                    "badge": "CFS",
                                    "tone": "good",
                                    "items": [
                                        {"label": "Net Income", "value": "?", "tone": "muted"},
                                        {"label": "Operating Cash", "value": "?", "tone": "muted"},
                                    ],
                                },
                                {
                                    "title": "Balance Sheet",
                                    "badge": "BS",
                                    "tone": "alt",
                                    "items": [
                                        {"label": "Cash & PP&E", "value": "?", "tone": "muted"},
                                        {"label": "Equity", "value": "?", "tone": "muted"},
                                    ],
                                },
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
            text=(
                "Depreciation rises by ten dollars, and the tax rate is twenty percent. "
                "By the end of the year, how does cash change?"
            ),
            pause_after=1.05,
            keywords={
                "depr": "ten dollars",
                "tax": "twenty percent",
                "cash": "cash change",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="depr", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="tax", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="cash", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _hook_header(
                        setup_beat="depr",
                        question_beat="cash",
                    ),
                    _waterfall(
                        steps=_WATERFALL_STEPS_MYSTERY,
                        reveal_beats=["depr", "tax", "tax", "cash", "cash"],
                    ),
                    {
                        "id": "depr-choices",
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
            text="Pause, and trace all three statements.",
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
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _hook_header(),
                    _waterfall(
                        steps=_WATERFALL_STEPS_MYSTERY,
                        reveal_beats=[None, None, None, None, None],
                    ),
                    {
                        "id": "depr-choices",
                        "type": "choice_pills",
                        "props": {
                            "options": _CHOICES,
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "pauseText": "Pause & trace all 3",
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
                "Most candidates say cash drops by ten dollars, or eight dollars. "
                "Both fail, because depreciation is a non-cash expense."
            ),
            pause_after=0.45,
            keywords={
                "fail": "Both fail",
                "non_cash": "non-cash expense",
            },
            sfx=[
                SfxTrigger(kind="stamp", anchor="fail", offset=0.0, gain_db=-7.5),
                SfxTrigger(kind="pop", anchor="non_cash", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "shocked",
                    "pointTarget": [740, 560],
                },
                "blocks": [
                    _hook_header(),
                    _waterfall(
                        steps=_WATERFALL_STEPS_MYSTERY,
                        reveal_beats=[None, None, None, None, None],
                    ),
                    {
                        "id": "trap-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "COMMON TRAP",
                            "revealBeats": ["fail", "non_cash"],
                            "lines": [
                                {"text": "{warn:-$10} and {warn:-$8} both fail!", "bold": True, "size": 34},
                                {"text": "Depreciation is a {gold:non-cash} expense.", "tone": "cream", "size": 30},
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
                "Walk the three statements in order. "
                "First, the Income Statement takes the hit. "
                "Next, Cash Flow adds it back. "
                "Finally, the Balance Sheet stays balanced."
            ),
            pause_after=0.45,
            keywords={
                "is_col": "Income Statement",
                "cfs_col": "Cash Flow",
                "bs_col": "Balance Sheet",
            },
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="is_col", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="cfs_col", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="bs_col", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 610],
                },
                "blocks": [
                    _concept_header("3-Statement", "Linkage", "Income Statement → Cash Flow → Balance Sheet"),
                    {
                        "id": "stmt-flow",
                        "type": "capital_stack",
                        "props": {
                            "title": "Tracing $10 Depreciation (20% Tax)",
                            "x": 60,
                            "y": 356,
                            "width": 960,
                            "height": 495,
                            "revealBeats": ["is_col", "cfs_col", "bs_col"],
                            "activeColBeats": ["is_col", "cfs_col", "bs_col"],
                            "columns": [
                                {
                                    "title": "Income Stmt",
                                    "badge": "IS",
                                    "tone": "warn",
                                    "items": [
                                        {"label": "EBIT", "value": "-$10", "tone": "warn", "revealBeat": "is_col"},
                                        {"label": "Tax (20%)", "value": "+$2", "tone": "alt", "revealBeat": "is_col"},
                                        {
                                            "label": "Net Income",
                                            "value": "-$8",
                                            "tone": "warn",
                                            "highlight": True,
                                            "revealBeat": "is_col",
                                        },
                                    ],
                                },
                                {
                                    "title": "Cash Flow",
                                    "badge": "CFS",
                                    "tone": "good",
                                    "items": [
                                        {"label": "Net Income", "value": "-$8", "tone": "warn", "revealBeat": "cfs_col"},
                                        {"label": "Add Depr.", "value": "+$10", "tone": "good", "revealBeat": "cfs_col"},
                                        {
                                            "label": "Net Cash",
                                            "value": "+$2",
                                            "tone": "good",
                                            "highlight": True,
                                            "revealBeat": "cfs_col",
                                        },
                                    ],
                                },
                                {
                                    "title": "Balance Sheet",
                                    "badge": "BS",
                                    "tone": "alt",
                                    "items": [
                                        {"label": "Cash", "value": "+$2", "tone": "good", "revealBeat": "bs_col"},
                                        {"label": "PP&E", "value": "-$10", "tone": "warn", "revealBeat": "bs_col"},
                                        {
                                            "label": "Ret. Earnings",
                                            "value": "-$8",
                                            "tone": "gold",
                                            "highlight": True,
                                            "revealBeat": "bs_col",
                                        },
                                    ],
                                },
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
                "Start on the Income Statement. Pre-tax income drops ten dollars. "
                "At a twenty percent tax rate, you save two dollars in taxes, "
                "so Net Income falls eight."
            ),
            pause_after=0.45,
            keywords={
                "ebit": "Pre-tax income",
                "tax_shield": "save two dollars",
                "net_inc": "falls eight",
            },
            sfx=[
                SfxTrigger(kind="draw", offset=0.05, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="tax_shield", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="net_inc", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [365, 620],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("3-Statement", "Bridge", "Income Statement & Tax Shield"),
                    _waterfall(
                        block_id="depr-waterfall-bridge",
                        steps=_WATERFALL_STEPS_SOLVED,
                        reveal_beats=["ebit", "tax_shield", "net_inc"],
                        y=356,
                        height=465,
                    ),
                    {
                        "id": "is-table",
                        "type": "compact_table",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "columns": ["Income Stmt", "Impact"],
                            "revealBeats": ["ebit", "tax_shield", "net_inc"],
                            "rows": [
                                ["Pre-Tax EBIT", "{warn:-$10}"],
                                ["Tax Shield (20%)", "{alt:+$2}"],
                                {"cells": ["Net Income", "{warn:-$8}"], "highlight": True},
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
                "Now move to Cash Flow. Start with negative eight, "
                "and add back ten dollars of non-cash depreciation. "
                "Cash rises two dollars. On the Balance Sheet, both sides drop eight."
            ),
            pause_after=0.45,
            keywords={
                "add_back": "add back ten",
                "cash_up": "Cash rises two",
                "bs_bal": "both sides drop",
            },
            sfx=[
                SfxTrigger(kind="riser", anchor="add_back", offset=-0.12, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="cash_up", offset=0.0, gain_db=-9.5),
                SfxTrigger(kind="pop", anchor="bs_bal", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [888, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _concept_header("3-Statement", "Bridge", "Cash Flow & Balance Sheet"),
                    _waterfall(
                        block_id="depr-waterfall-bridge",
                        steps=_WATERFALL_STEPS_SOLVED,
                        reveal_beats=[None, None, None, "add_back", "cash_up"],
                        y=356,
                        height=465,
                    ),
                    {
                        "id": "bs-table",
                        "type": "compact_table",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "columns": ["Balance Sheet", "Impact"],
                            "revealBeats": ["cash_up", "bs_bal", "bs_bal"],
                            "rows": [
                                ["Cash (Asset)", "{good:+$2}"],
                                ["PP&E (Asset)", "{warn:-$10}"],
                                {"cells": ["Assets = Equity", "{gold:-$8 = -$8}"], "highlight": True},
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
            text="Cash goes up by two dollars. That is the depreciation tax shield.",
            pause_after=0.90,
            keywords={
                "two_dollars": "two dollars",
                "shield": "tax shield",
            },
            sfx=[
                SfxTrigger(kind="chime", anchor="two_dollars", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _waterfall(
                        block_id="depr-waterfall-verdict",
                        steps=_WATERFALL_STEPS_SOLVED,
                        reveal_beats=[None, None, None, None, None],
                        y=198,
                        height=445,
                    ),
                    {
                        "id": "verdict-choices",
                        "type": "choice_pills",
                        "props": {
                            "options": _CHOICES,
                            "x": 140,
                            "y": 690,
                            "width": 800,
                            "showAnswer": True,
                            "correctIndex": 2,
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
                            "revealBeats": ["two_dollars", "shield"],
                            "lines": [
                                {"text": "{good:+$2 Cash ✓} · {gold:Tax Shield}", "bold": True, "size": 36},
                                {"text": "Assets -$8 = Retained Earnings -$8.", "size": 29},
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
                "Now flip the tax rate from twenty percent to forty percent. "
                "Does cash go up by two dollars, or four dollars? "
                "Drop your answer below."
            ),
            pause_after=0.35,
            keywords={
                "forty": "forty percent",
                "four_dollars": "four dollars",
            },
            sfx=[
                SfxTrigger(kind="whoosh", anchor="forty", offset=0.0, gain_db=-11.5),
                SfxTrigger(kind="pop", anchor="four_dollars", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [888, 520],
                },
                "blocks": [
                    _concept_header("3-Statement", "Tax Shield", "Finance class #04"),
                    _waterfall(
                        block_id="depr-waterfall-outro",
                        steps=_WATERFALL_STEPS_OUTRO_MORPH,
                        reveal_beats=[None, None, None, None, None],
                        y=356,
                        height=465,
                        title="Tax Rate Flip: 20% → 40%",
                    ),
                    {
                        "id": "outro-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "YOUR TURN",
                            "revealBeats": ["forty", "four_dollars"],
                            "lines": [
                                {"text": "Tax rate flips {gold:20% → 40%}", "bold": True, "size": 34},
                                {"text": "Cash up {good:+$2} or {gold:+$4}? Drop it below!", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the Finance class #04 3-Statement Depreciation EpisodeSpec."""
    return EPISODE
