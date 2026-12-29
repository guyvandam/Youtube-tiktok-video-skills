"""Flagship Quant Episode #04: 4 Dice, At Least Two Match (Birthday Paradox with Dice)."""

from __future__ import annotations

from fractions import Fraction
import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_OPTIONS: list[str] = ["Take the bet", "Pass"]


def _quant_header(subtitle: str = "") -> dict[str, Any]:
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": {
            "label": "Quant interview",
            "number": "#04",
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _dice_stage(
    *,
    dice: list[int],
    fractions: list[str] | None = None,
    reveal_beats: list[str] | None = None,
    reveal_dur: float = 0.38,
    match_indices: list[int] | None = None,
    scoreboard: dict[str, Any] | None = None,
    initial_scoreboard: dict[str, Any] | None = None,
    trials: list[dict[str, Any]] | None = None,
    trial_dur: float | None = None,
    morph_to_count: int | None = None,
    morph_beat: str | None = None,
    morph_dur: float = 0.95,
    y: int = 365,
    height: int = 460,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "dice": list(dice),
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if fractions is not None:
        props["fractions"] = list(fractions)
    if reveal_beats is not None:
        props["revealBeats"] = list(reveal_beats)
        props["revealDur"] = reveal_dur
    if match_indices is not None:
        props["matchIndices"] = list(match_indices)
    if scoreboard is not None:
        props["scoreboard"] = dict(scoreboard)
    if initial_scoreboard is not None:
        props["initialScoreboard"] = dict(initial_scoreboard)
    if trials is not None:
        props["trials"] = [dict(tr) for tr in trials]
    if trial_dur is not None:
        props["trialDur"] = trial_dur
    if morph_to_count is not None:
        props["morphToCount"] = morph_to_count
    if morph_beat is not None:
        props["morphBeat"] = morph_beat
        props["morphDur"] = morph_dur
    return {
        "id": "dice-stage",
        "type": "dice_row",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify exact 4-dice and 3-dice match probabilities plus 100,000-trial Monte Carlo."""
    all_diff_4 = Fraction(6 * 5 * 4 * 3, 6**4)
    match_4 = Fraction(1, 1) - all_diff_4
    assert all_diff_4 == Fraction(5, 18), f"Expected 5/18, got {all_diff_4}"
    assert match_4 == Fraction(13, 18), f"Expected 13/18, got {match_4}"

    all_diff_3 = Fraction(6 * 5 * 4, 6**3)
    match_3 = Fraction(1, 1) - all_diff_3
    assert all_diff_3 == Fraction(5, 9), f"Expected 5/9, got {all_diff_3}"
    assert match_3 == Fraction(4, 9), f"Expected 4/9, got {match_3}"

    rng = random.Random(20261226)
    trials = 100_000
    matches_4 = 0
    matches_3 = 0
    for _ in range(trials):
        r1 = rng.randrange(1, 7)
        r2 = rng.randrange(1, 7)
        r3 = rng.randrange(1, 7)
        r4 = rng.randrange(1, 7)
        if len({r1, r2, r3, r4}) < 4:
            matches_4 += 1
        if len({r1, r2, r3}) < 3:
            matches_3 += 1

    mc_4 = matches_4 / trials
    mc_3 = matches_3 / trials
    exact_4 = float(match_4)
    exact_3 = float(match_3)
    assert abs(mc_4 - exact_4) <= 0.005, (
        f"4-dice Monte Carlo {mc_4:.5f} deviated from exact {exact_4:.5f} by > 0.5%"
    )
    assert abs(mc_3 - exact_3) <= 0.005, (
        f"3-dice Monte Carlo {mc_3:.5f} deviated from exact {exact_3:.5f} by > 0.5%"
    )

    if payload:
        if "exact_match_4" in payload:
            assert str(payload["exact_match_4"]) == "13/18"
        if "exact_all_diff_4" in payload:
            assert str(payload["exact_all_diff_4"]) == "5/18"
        if "exact_match_3" in payload:
            assert str(payload["exact_match_3"]) == "4/9"
        if "answer" in payload:
            assert str(payload["answer"]) == "Take the bet"

    return {
        "exact_match_4": f"{match_4.numerator}/{match_4.denominator}",
        "exact_match_4_pct": round(exact_4 * 100.0, 2),
        "exact_all_diff_4": f"{all_diff_4.numerator}/{all_diff_4.denominator}",
        "exact_all_diff_4_pct": round(float(all_diff_4) * 100.0, 2),
        "exact_match_3": f"{match_3.numerator}/{match_3.denominator}",
        "exact_match_3_pct": round(exact_3 * 100.0, 2),
        "monte_carlo_trials": trials,
        "mc_match_4_pct": round(mc_4 * 100.0, 2),
        "mc_match_3_pct": round(mc_3 * 100.0, 2),
        "answer": "Take the bet",
    }


EPISODE = EpisodeSpec(
    slug="quant_four_dice_match_demo",
    track="quant",
    title="4 Dice, At Least Two Match",
    badge="Quant interview #04",
    has_host=True,
    host_persona="quant",
    payload={
        "episode_number": "#04",
        "archetype": "dice_complement",
        "dice_count": 4,
        "bonus_dice_count": 3,
        "exact_match_4": "13/18",
        "exact_all_diff_4": "5/18",
        "exact_match_3": "4/9",
        "match_4_pct": 72.22,
        "all_diff_4_pct": 27.78,
        "match_3_pct": 44.44,
        "answer": "Take the bet",
        "options": list(_OPTIONS),
        "correct_index": 0,
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 560],
        },
        "cover_blocks": [
            _quant_header("4 fair dice · at least two match?"),
            _dice_stage(dice=[1, 4, 2, 6], y=365, height=450),
            {
                "id": "quant-choices",
                "type": "choice_pills",
                "props": {
                    "prompt": "Would you take this bet?",
                    "options": list(_OPTIONS),
                    "x": 415,
                    "y": 970,
                    "width": 590,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "Roll 4 fair dice. At least 2 match: take the bet or pass?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Optiver says if you get this dice bet wrong, "
                "you're not ready for the trading floor."
            ),
            pause_after=0.25,
            keywords={"dice": "dice bet"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="dice", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("4 fair dice · Optiver floor test"),
                    _dice_stage(dice=[1, 4, 2, 6], y=365, height=450),
                    {
                        "id": "hook-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "OPTIVER CHALLENGE",
                            "lines": [
                                {"text": "Roll {gold:4 fair dice} once", "bold": True, "size": 34},
                                {"text": "Would you take this {good:even-money} bet?", "size": 30},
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
                "We roll four fair dice. If at least two match, you win. "
                "If all four are different, I win. Would you take this bet?"
            ),
            pause_after=1.05,
            keywords={"match": "two match", "different": "all four are different"},
            sfx=[
                SfxTrigger(kind="pop", anchor="match", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("At least two match vs. all four different"),
                    _dice_stage(dice=[2, 5, 3, 6], y=365, height=450),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Would you take this bet?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 970,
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
            text="Pause, and lock in your choice.",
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
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("At least two match vs. all four different"),
                    _dice_stage(dice=[2, 5, 3, 6], y=365, height=450),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Would you take this bet?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "pauseText": "Pause & lock your bet",
                            "pauseSeconds": 3,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="trial",
            scene="trial",
            style="twist",
            text=(
                "Let's test live rolls. Roll one: pair of fours, you win. "
                "Roll two: pair of twos, you win again. Two zero."
            ),
            pause_after=0.40,
            keywords={
                "roll1": "Roll one",
                "fours": "pair of fours",
                "roll2": "Roll two",
                "twos": "pair of twos",
                "two_zero": "Two zero",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="roll1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="fours", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="roll2", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="two_zero", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "surprised",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Live Trial · Host vs. You"),
                    _dice_stage(
                        dice=[1, 4, 2, 6],
                        initial_scoreboard={
                            "leftName": "Host",
                            "leftScore": 0,
                            "rightName": "You",
                            "rightScore": 0,
                        },
                        trial_dur=0.78,
                        trials=[
                            {
                                "beat": "roll1",
                                "dice": [4, 2, 4, 6],
                                "matchIndices": [0, 2],
                                "scoreboard": {
                                    "leftName": "Host",
                                    "leftScore": 0,
                                    "rightName": "You",
                                    "rightScore": 1,
                                },
                            },
                            {
                                "beat": "roll2",
                                "dice": [2, 5, 2, 1],
                                "matchIndices": [0, 2],
                                "scoreboard": {
                                    "leftName": "Host",
                                    "leftScore": 0,
                                    "rightName": "You",
                                    "rightScore": 2,
                                },
                            },
                        ],
                        y=365,
                        height=460,
                    ),
                    {
                        "id": "trial-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "LIVE TRIAL",
                            "revealBeats": ["fours", "twos"],
                            "lines": [
                                {"text": "Roll 1: matching {gold:4s} -> {good:You win!}", "bold": True, "size": 32},
                                {"text": "Roll 2: matching {gold:2s} -> {good:You lead 2-0!}", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="sim",
            scene="sim",
            style="explain",
            text=(
                "Simulate one thousand games. All four different hits twenty-eight percent. "
                "At least one match wins seventy-two percent!"
            ),
            pause_after=0.45,
            keywords={
                "different": "twenty-eight percent",
                "match": "seventy-two percent",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="different", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="chime", anchor="match", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 540],
                },
                "blocks": [
                    _quant_header("1,000-Game Monte Carlo Simulation"),
                    {
                        "id": "sim-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 420,
                            "width": 952,
                            "revealBeats": ["different", "match"],
                            "revealDur": 0.55,
                            "items": [
                                {
                                    "label": "All different (Host wins)",
                                    "pct": 28,
                                    "valueLabel": "28%",
                                    "tone": "warn",
                                },
                                {
                                    "label": "At least one match (You win)",
                                    "pct": 72,
                                    "valueLabel": "72%",
                                    "tone": "good",
                                },
                            ],
                        },
                    },
                    {
                        "id": "sim-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "1,000 SIMULATED GAMES",
                            "lines": [
                                {"text": "Matches win {good:72%} of the time", "bold": True, "size": 33},
                                {"text": "Now let's prove why in 10 seconds", "tone": "muted", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="complement",
            scene="proof",
            style="explain",
            text=(
                "Here is the quant trick. Instead of counting matches, "
                "count the opposite: all four dice different."
            ),
            pause_after=0.35,
            keywords={"opposite": "count the opposite"},
            sfx=[
                SfxTrigger(kind="pop", anchor="opposite", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Flip It: Count the Complement"),
                    _dice_stage(dice=[1, 2, 3, 4], y=365, height=460),
                    {
                        "id": "complement-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "COMPLEMENT TRICK",
                            "formulaBox": "P(match) = 1 - P(all different)",
                            "lines": [
                                {"text": "Count {gold:zero matches}, then subtract from 1", "bold": True, "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="fractions",
            scene="proof",
            style="explain",
            text=(
                "Die one can be anything: six sixths. Die two avoids it: five sixths. "
                "Die three avoids both: four sixths. And die four has three sixths left."
            ),
            pause_after=0.45,
            keywords={
                "f1": "six sixths",
                "f2": "five sixths",
                "f3": "four sixths",
                "f4": "three sixths",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="f1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="f2", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="f3", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="f4", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 710],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Probability All 4 Dice Are Different"),
                    _dice_stage(
                        dice=[1, 2, 3, 4],
                        fractions=["6/6", "5/6", "4/6", "3/6"],
                        reveal_beats=["f1", "f2", "f3", "f4"],
                        reveal_dur=0.38,
                        y=365,
                        height=460,
                    ),
                    {
                        "id": "fractions-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "COMPLEMENT PRODUCT",
                            "formulaBox": "6/6 × 5/6 × 4/6 × 3/6 = 5/18",
                            "lines": [
                                {"text": "Each new die loses {warn:one} open face", "bold": True, "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="reveal",
            scene="reveal",
            style="twist",
            text=(
                "Multiply them out: twenty-seven point eight percent all different. "
                "Subtract from one, and you get seventy-two point two percent. Easy yes!"
            ),
            pause_after=0.90,
            keywords={
                "all_diff": "twenty-seven point eight",
                "match_win": "seventy-two point two",
            },
            sfx=[
                SfxTrigger(kind="riser", anchor="all_diff", offset=-0.10, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="match_win", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("Exact Answer: 72.2% Win Rate"),
                    {
                        "id": "final-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 380,
                            "width": 952,
                            "revealBeats": ["all_diff", "match_win"],
                            "revealDur": 0.50,
                            "items": [
                                {
                                    "label": "All 4 different (5/18)",
                                    "pct": 27.8,
                                    "valueLabel": "27.8%",
                                    "tone": "warn",
                                },
                                {
                                    "label": "At least 2 match (13/18) ✓",
                                    "pct": 72.2,
                                    "valueLabel": "72.2%",
                                    "tone": "good",
                                },
                            ],
                        },
                    },
                    {
                        "id": "quant-choices-final",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Would you take this bet?",
                            "options": list(_OPTIONS),
                            "correctIndex": 0,
                            "showAnswer": True,
                            "x": 415,
                            "y": 970,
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
                "Now drop down to just three dice. Are the odds still in your favor, "
                "or does the house take over? Drop your percentage below."
            ),
            pause_after=0.35,
            keywords={"three_dice": "three dice"},
            sfx=[
                SfxTrigger(kind="pop", anchor="three_dice", offset=0.0, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Bonus: Drop to 3 Dice"),
                    _dice_stage(
                        dice=[1, 2, 3, 4],
                        morph_to_count=3,
                        morph_beat="three_dice",
                        morph_dur=0.95,
                        y=365,
                        height=450,
                    ),
                    {
                        "id": "quant-outro",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "FOLLOW · BONUS",
                            "lines": [
                                {"text": "Now roll just {gold:3 fair dice}!", "bold": True, "size": 34},
                                {"text": "Still your edge, or does the {warn:house} win?", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the canonical Quant #04 Four-Dice Match EpisodeSpec."""
    return EPISODE
