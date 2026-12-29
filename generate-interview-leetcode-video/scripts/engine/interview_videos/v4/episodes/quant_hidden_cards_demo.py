"""Flagship Quant Episode #01: Two Hidden Cards — Can You Beat 50%?"""

from __future__ import annotations

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger


def _quant_header(subtitle: str = "") -> dict:
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": {
            "label": "Quant interview",
            "number": "#01",
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _card_pair(
    *,
    revealed_left: bool = True,
    revealed_right: bool = False,
    already_revealed_left: bool = False,
    flip_props: dict | None = None,
) -> dict:
    left_card: dict = {
        "value": 37,
        "hiddenLabel": "?",
        "revealed": revealed_left,
        "tone": "ivory",
        "label": "your card",
        "badge": "FLIPPED" if revealed_left else "",
    }
    if already_revealed_left:
        left_card["alreadyRevealed"] = True
    props: dict = {
        "x": 140,
        "y": 350,
        "width": 800,
        "cards": [
            left_card,
            {
                "value": 71,
                "hiddenLabel": "?",
                "revealed": revealed_right,
                "tone": "mint",
                "label": "hidden card",
            },
        ],
    }
    if flip_props:
        props.update(flip_props)
    return {
        "id": "hidden-cards",
        "type": "card_pair",
        "props": props,
    }


def _number_line(
    *,
    show_points: bool = True,
    points_mode: str | None = None,
    points_reveal_p: dict | float | None = None,
    threshold: float | None = None,
    threshold_from: float | None = None,
    threshold_to: float | None = None,
    threshold_beat: str | None = None,
    band: dict | None = None,
    infinity_stretch_p: dict | float | None = None,
    y: int = 634,
) -> dict:
    mode = points_mode or ("both" if show_points else "left")
    if mode == "none":
        points: list[dict] = []
    elif mode == "left":
        points = [
            {"value": 37, "label": "37", "tone": "white", "labelAbove": True},
        ]
    elif mode == "both_right_delayed":
        points = [
            {"value": 37, "label": "37", "tone": "white", "labelAbove": True},
            {"value": 71, "label": "71", "tone": "good", "labelAbove": True, "delayed": True},
        ]
    else:
        points = [
            {"value": 37, "label": "37", "tone": "white", "labelAbove": True},
            {"value": 71, "label": "71", "tone": "good", "labelAbove": True},
        ]
    props: dict = {
        "min": 0,
        "max": 100,
        "mid": 50,
        "points": points,
        "thresholdLabel": "my threshold",
        "x": 60,
        "y": y,
        "width": 960,
        "height": 244,
    }
    if points_reveal_p is not None:
        props["pointsRevealP"] = points_reveal_p
    if threshold is not None:
        props["threshold"] = threshold
    if threshold_from is not None and threshold_to is not None:
        props["thresholdFrom"] = threshold_from
        props["thresholdTo"] = threshold_to
        props["thresholdDur"] = 1.0
        if threshold_beat:
            props["thresholdBeat"] = threshold_beat
    if band is not None:
        props["band"] = band
    if infinity_stretch_p is not None:
        props["infinityStretchP"] = infinity_stretch_p
    return {
        "id": "quant-number-line",
        "type": "number_line",
        "props": props,
    }


EPISODE = EpisodeSpec(
    slug="quant_hidden_cards_demo",
    track="quant",
    title="Two Hidden Cards: Can You Beat 50%?",
    badge="Quant interview #01",
    has_host=True,
    host_persona="quant",
    payload={
        "a": 37,
        "b": 71,
        "lo": 0,
        "hi": 100,
        "answer": "Yes, >50%",
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 460],
        },
        "cover_blocks": [
            _quant_header("Two hidden numbers. Can you beat 50%?"),
            _card_pair(revealed_left=True, revealed_right=False),
            _number_line(show_points=False, threshold=50),
            {
                "id": "quant-choices",
                "type": "choice_pills",
                "props": {
                    "prompt": "Can you beat 50%?",
                    "options": ["No, 50% max", "Yes, >50%"],
                    "x": 415,
                    "y": 1035,
                    "width": 590,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "Two hidden cards. Can you beat 50%?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Jane Street says that if you can't solve this two-card puzzle, "
                "you don't have a place with us. "
                "Two cards hold different numbers between zero and one hundred. "
                "You flip one, and see thirty-seven."
            ),
            pause_after=0.35,
            keywords={"flip": "flip", "thirty": "thirty-seven"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="flip", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [480, 440],
                },
                "blocks": [
                    _quant_header("Two different numbers in 0..100"),
                    _card_pair(
                        revealed_left=True,
                        revealed_right=False,
                        flip_props={"flipBeat": "flip", "flipDur": 0.45},
                    ),
                    _number_line(
                        points_mode="left",
                        points_reveal_p={"from": 0, "to": 1, "beat": "thirty", "dur": 0.30},
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="Can you guess if the hidden card is bigger, more than half the time?",
            pause_after=1.10,
            keywords={"fifty": "half"},
            sfx=[
                SfxTrigger(kind="pop", anchor="fifty", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("Two different numbers in 0..100"),
                    _card_pair(revealed_left=True, revealed_right=False),
                    _number_line(points_mode="left"),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Can you beat 50%?",
                            "options": ["No, 50% max", "Yes, >50%"],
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
                    _quant_header("Two different numbers in 0..100"),
                    _card_pair(revealed_left=True, revealed_right=False),
                    _number_line(points_mode="left"),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Can you beat 50%?",
                            "options": ["No, 50% max", "Yes, >50%"],
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "pauseText": "Pause & give it a try",
                            "pauseSeconds": 3,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="naive",
            scene="naive",
            style="explain",
            text=(
                "Guessing blindly only gives fifty percent. "
                "Suppose the hidden card is seventy-one. "
                "The secret weapon? Pick a random threshold T on the number line. "
                "Below T, guess bigger; above T, guess smaller."
            ),
            pause_after=0.45,
            keywords={"seventy": "seventy-one", "threshold": "threshold"},
            sfx=[
                SfxTrigger(kind="pop", anchor="seventy", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="draw", anchor="threshold", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 740],
                },
                "blocks": [
                    _quant_header("The Random Threshold Trick"),
                    _card_pair(
                        revealed_left=True,
                        already_revealed_left=True,
                        revealed_right=True,
                        flip_props={"flipBeat": "seventy", "flipDur": 0.45},
                    ),
                    _number_line(
                        points_mode="both_right_delayed",
                        points_reveal_p={"from": 0, "to": 1, "beat": "seventy", "dur": 0.35},
                        threshold_from=5,
                        threshold_to=50,
                        threshold_beat="threshold",
                    ),
                    {
                        "id": "naive-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "STRATEGY",
                            "lines": [
                                {"text": "Pick random threshold {gold:T} in 0..100", "bold": True, "size": 33},
                                {"text": "card < T → guess {good:bigger}", "size": 30},
                                {"text": "card > T → guess {alt:smaller}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="case_below",
            scene="case_below",
            style="explain",
            text=(
                "If T lands below both numbers, say at eighteen, "
                "you always guess smaller, winning half the time."
            ),
            pause_after=0.35,
            keywords={"below": "below"},
            sfx=[
                SfxTrigger(kind="click", anchor="below", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [280, 740],
                },
                "blocks": [
                    _quant_header("Case 1: Threshold Below Both"),
                    _card_pair(revealed_left=True, revealed_right=True),
                    _number_line(
                        show_points=True,
                        threshold_from=50,
                        threshold_to=18,
                        threshold_beat="below",
                        band={"from": 0, "to": 37, "tone": "red", "label": "T < both → 50%"},
                    ),
                    {
                        "id": "below-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "CASE 1 · T = 18",
                            "lines": [
                                {"text": "below both: always {warn:\"smaller\"}", "bold": True, "size": 33},
                                {"text": "right only if you flipped big → {gold:50%}", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="case_above",
            scene="case_above",
            style="explain",
            text=(
                "If T lands above both numbers, at eighty-six, "
                "you always guess bigger, again winning fifty percent."
            ),
            pause_after=0.50,
            keywords={"above": "above"},
            sfx=[
                SfxTrigger(kind="click", anchor="above", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [820, 740],
                },
                "blocks": [
                    _quant_header("Case 2: Threshold Above Both"),
                    _card_pair(revealed_left=True, revealed_right=True),
                    _number_line(
                        show_points=True,
                        threshold_from=18,
                        threshold_to=86,
                        threshold_beat="above",
                        band={"from": 71, "to": 100, "tone": "blue", "label": "T > both → 50%"},
                    ),
                    {
                        "id": "above-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "CASE 2 · T = 86",
                            "lines": [
                                {"text": "above both: always {alt:\"bigger\"}", "bold": True, "size": 33},
                                {"text": "right only if you flipped small → {gold:50%}", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="case_between",
            scene="case_between",
            style="twist",
            text=(
                "Now watch what happens when T lands between them, at fifty. "
                "Thirty-seven is below fifty, so you say bigger, right one hundred percent of the time!"
            ),
            pause_after=0.50,
            keywords={"between": "between", "hundred": "hundred"},
            sfx=[
                SfxTrigger(kind="draw", anchor="between", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="chime", anchor="hundred", offset=0.0, gain_db=-9.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 740],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Case 3: Threshold Between Them!"),
                    _card_pair(revealed_left=True, revealed_right=True),
                    _number_line(
                        show_points=True,
                        threshold_from=86,
                        threshold_to=50,
                        threshold_beat="between",
                        band={"from": 37, "to": 71, "tone": "green", "label": "between → 100%!"},
                    ),
                    {
                        "id": "between-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "CASE 3 · T = 50",
                            "lines": [
                                {"text": "37 is below 50 → {good:\"bigger\"}", "bold": True, "size": 34},
                                {"text": "71 is above 50 → {good:\"smaller\"}", "size": 31},
                                {"text": "{good:✓ right 100% of the time!}", "bold": True, "size": 32},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="proof",
            scene="proof",
            style="explain",
            text=(
                "Because the numbers differ, there is always a gap between them. "
                "Outside gives fifty percent; between gives one hundred, so your win rate strictly beats fifty."
            ),
            pause_after=0.55,
            keywords={"strictly": "strictly"},
            sfx=[
                SfxTrigger(kind="riser", anchor="strictly", offset=-0.15, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Why Win Rate Strictly Beats 50%"),
                    {
                        "id": "quant-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 355,
                            "width": 952,
                            "items": [
                                {"label": "Threshold outside", "pct": 50, "valueLabel": "50%", "tone": "alt"},
                                {"label": "Threshold between", "pct": 100, "valueLabel": "100%", "tone": "good"},
                                {"label": "Overall win rate", "pct": 67, "valueLabel": "> 50%", "tone": "gold"},
                            ],
                        },
                    },
                    {
                        "id": "proof-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "formulaBox": "P(win) = 50% + ½ · P(T between)",
                            "lines": [
                                {"text": "Any gap a ≠ b gives {good:P(T between) > 0}", "bold": True, "size": 31},
                                {"text": "For 37 & 71: P(win) = {gold:67%}", "size": 30},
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
            text="So yes, you can always beat fifty percent, even without knowing the distribution.",
            pause_after=1.15,
            keywords={"yes": "yes"},
            sfx=[
                SfxTrigger(kind="chime", anchor="yes", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("Final Answer"),
                    _card_pair(revealed_left=True, revealed_right=True),
                    _number_line(
                        show_points=True,
                        threshold=50,
                        band={"from": 37, "to": 71, "tone": "green", "label": "P(win) = 67% > 50%"},
                    ),
                    {
                        "id": "quant-choices-final",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Can you beat 50%?",
                            "options": ["No, 50% max", "Yes, >50%"],
                            "correctIndex": 1,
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
                "What if the numbers can be any real number, "
                "from negative infinity to positive infinity? "
                "Does this trick still work? Comment your answer."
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
                    _quant_header("Bonus: −∞ to +∞"),
                    _card_pair(revealed_left=True, revealed_right=True),
                    _number_line(
                        show_points=True,
                        threshold=50,
                        band={"from": 37, "to": 71, "tone": "green", "label": "Still > 50% on (−∞, +∞)?"},
                        infinity_stretch_p={"from": 0, "to": 1, "start": 0.15, "dur": 1.2},
                    ),
                    {
                        "id": "quant-outro",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "FOLLOW · BONUS",
                            "lines": [
                                {"text": "Follow for more {gold:quant} puzzles!", "bold": True, "size": 34},
                                {"text": "Does it still work on (−∞, +∞)? Comment!", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
