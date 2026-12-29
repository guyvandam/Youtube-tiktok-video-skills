"""Flagship Quant Episode #06: 10 Fair Coins, Exactly 5 Heads (Binomial Mode Trap)."""

from __future__ import annotations

from fractions import Fraction
import math
import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_OPTIONS: list[str] = ["Take the bet", "Pass"]
_NEUTRAL_COINS: list[str] = ["?"] * 10
_DIST_LABELS: list[str] = ["2", "3", "4", "5", "6", "7", "8"]
_DIST_VALUES: list[float] = [4.4, 11.7, 20.5, 24.6, 20.5, 11.7, 4.4]


def _quant_header(subtitle: str = "") -> dict[str, Any]:
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": {
            "label": "Quant interview",
            "number": "#06",
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _coin_stage(
    *,
    coins: list[Any],
    rows: int = 2,
    cols: int = 5,
    scoreboard: dict[str, Any] | None = None,
    initial_scoreboard: dict[str, Any] | None = None,
    trials: list[dict[str, Any]] | None = None,
    trial_dur: float | None = None,
    toss_beat: str | None = None,
    toss_dur: float = 0.85,
    sim_summary: str | None = None,
    bias_label: str | None = None,
    y: int = 365,
    height: int = 460,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "rows": rows,
        "cols": cols,
        "coins": list(coins),
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if scoreboard is not None:
        props["scoreboard"] = dict(scoreboard)
    if initial_scoreboard is not None:
        props["initialScoreboard"] = dict(initial_scoreboard)
    if trials is not None:
        props["trials"] = [dict(tr) for tr in trials]
    if trial_dur is not None:
        props["trialDur"] = trial_dur
    if toss_beat is not None:
        props["tossBeat"] = toss_beat
        props["tossDur"] = toss_dur
    if sim_summary is not None:
        props["simSummary"] = sim_summary
    if bias_label is not None:
        props["biasLabel"] = bias_label
    return {
        "id": "coin-stage",
        "type": "coin_grid",
        "props": props,
    }


def _distribution_stage(
    *,
    title: str,
    callout: str,
    highlight_indices: list[int],
    reveal_beats: list[str | None] | None = None,
    reveal_dur: float = 0.45,
    y: int = 365,
    height: int = 460,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "title": title,
        "labels": list(_DIST_LABELS),
        "values": list(_DIST_VALUES),
        "modeIndex": 3,
        "highlightIndices": list(highlight_indices),
        "callout": callout,
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if reveal_beats is not None:
        props["revealBeats"] = list(reveal_beats)
        props["revealDur"] = reveal_dur
    return {
        "id": "dist-bars",
        "type": "distribution_bars",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify exact 10-coin and 100-coin binomial probabilities plus 100,000-trial Monte Carlo."""
    exact_5 = Fraction(math.comb(10, 5), 2**10)
    house_10 = Fraction(1, 1) - exact_5
    neighbors_4_6 = Fraction(math.comb(10, 4) + math.comb(10, 6), 2**10)
    assert exact_5 == Fraction(252, 1024), f"Expected 252/1024, got {exact_5}"
    assert house_10 == Fraction(772, 1024), f"Expected 772/1024, got {house_10}"
    assert round(float(exact_5) * 100.0, 2) == 24.61
    assert round(float(house_10) * 100.0, 2) == 75.39
    assert round(float(neighbors_4_6) * 100.0, 2) == 41.02

    exact_50_of_100 = Fraction(math.comb(100, 50), 2**100)
    exact_50_pct = round(float(exact_50_of_100) * 100.0, 2)
    assert exact_50_pct == 7.96, f"Expected 7.96%, got {exact_50_pct}%"

    rng = random.Random(20261228)
    trials = 100_000
    hits_5 = 0
    for _ in range(trials):
        heads = rng.getrandbits(10).bit_count()
        if heads == 5:
            hits_5 += 1

    mc_exact_5 = hits_5 / trials
    exact_5_f = float(exact_5)
    assert abs(mc_exact_5 - exact_5_f) <= 0.005, (
        f"10-coin Monte Carlo {mc_exact_5:.5f} deviated from exact {exact_5_f:.5f} by > 0.5%"
    )

    if payload:
        if "exact_five_heads" in payload:
            assert str(payload["exact_five_heads"]) == "252/1024"
        if "exact_house_win" in payload:
            assert str(payload["exact_house_win"]) == "772/1024"
        if "exact_50_of_100_pct" in payload:
            assert abs(float(payload["exact_50_of_100_pct"]) - 7.96) < 1e-6
        if "answer" in payload:
            assert str(payload["answer"]) == "Pass"

    return {
        "exact_five_heads": "252/1024",
        "exact_five_heads_reduced": f"{exact_5.numerator}/{exact_5.denominator}",
        "exact_five_heads_pct": round(exact_5_f * 100.0, 2),
        "exact_house_win": "772/1024",
        "exact_house_win_pct": round(float(house_10) * 100.0, 2),
        "neighbors_4_6_pct": round(float(neighbors_4_6) * 100.0, 2),
        "exact_50_of_100_pct": exact_50_pct,
        "monte_carlo_trials": trials,
        "mc_five_heads_pct": round(mc_exact_5 * 100.0, 2),
        "answer": "Pass",
    }


EPISODE = EpisodeSpec(
    slug="quant_ten_coins_demo",
    track="quant",
    title="10 Fair Coins, Exactly 5 Heads",
    badge="Quant interview #06",
    has_host=True,
    host_persona="quant",
    payload={
        "episode_number": "#06",
        "archetype": "binomial_coins",
        "coin_count": 10,
        "target_heads": 5,
        "bonus_coin_count": 100,
        "bonus_target_heads": 50,
        "exact_five_heads": "252/1024",
        "exact_house_win": "772/1024",
        "five_heads_pct": 24.61,
        "house_win_pct": 75.39,
        "neighbors_4_6_pct": 41.02,
        "exact_50_of_100_pct": 7.96,
        "answer": "Pass",
        "options": list(_OPTIONS),
        "correct_index": 1,
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 560],
        },
        "cover_blocks": [
            _quant_header("10 fair coins · exactly 5 heads?"),
            _coin_stage(coins=_NEUTRAL_COINS, y=365, height=450),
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
        "hook": "Flip 10 fair coins. Exactly 5 heads: take the bet or pass?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Jane Street says that if you can solve this coin-flip bet, "
                "you can work with us."
            ),
            pause_after=0.25,
            keywords={"coin": "coin-flip bet"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="coin", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("10 fair coins · Jane Street interview"),
                    _coin_stage(coins=_NEUTRAL_COINS, y=365, height=450),
                    {
                        "id": "hook-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "JANE STREET CHALLENGE",
                            "lines": [
                                {"text": "Flip {gold:10 fair coins} once", "bold": True, "size": 34},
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
                "We flip ten fair coins. If we get exactly five heads, you win. "
                "Anything else, I win. Would you take this bet?"
            ),
            pause_after=1.05,
            keywords={"five": "five heads", "anything": "Anything else"},
            sfx=[
                SfxTrigger(kind="pop", anchor="five", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("Exactly 5 heads vs. any other count"),
                    _coin_stage(coins=_NEUTRAL_COINS, y=365, height=450),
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
                    _quant_header("Exactly 5 heads vs. any other count"),
                    _coin_stage(coins=_NEUTRAL_COINS, y=365, height=450),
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
                "Let's run two live tosses. Toss one lands six heads, four tails: house wins. "
                "Toss two lands four heads, six tails: house wins again. Two zero."
            ),
            pause_after=0.40,
            keywords={
                "toss1": "Toss one",
                "house1": "four tails",
                "toss2": "Toss two",
                "house2": "six tails",
                "two_zero": "Two zero",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="toss1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="house1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="toss2", offset=0.0, gain_db=-10.5),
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
                    _coin_stage(
                        coins=_NEUTRAL_COINS,
                        initial_scoreboard={
                            "leftName": "Host",
                            "leftScore": 0,
                            "rightName": "You",
                            "rightScore": 0,
                        },
                        trial_dur=0.78,
                        trials=[
                            {
                                "beat": "toss1",
                                "coins": [
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                ],
                                "scoreboard": {
                                    "leftName": "Host",
                                    "leftScore": 1,
                                    "rightName": "You",
                                    "rightScore": 0,
                                },
                            },
                            {
                                "beat": "toss2",
                                "coins": [
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                    {"side": "H", "highlight": True},
                                    "T",
                                ],
                                "scoreboard": {
                                    "leftName": "Host",
                                    "leftScore": 2,
                                    "rightName": "You",
                                    "rightScore": 0,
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
                            "revealBeats": ["house1", "house2"],
                            "lines": [
                                {"text": "Toss 1: {gold:6H / 4T} -> {warn:House wins!}", "bold": True, "size": 32},
                                {"text": "Toss 2: {gold:4H / 6T} -> {warn:Host leads 2-0!}", "size": 30},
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
                "Simulate one thousand games. Exactly five heads hits twenty-five percent. "
                "Any other count wins seventy-five percent!"
            ),
            pause_after=0.45,
            keywords={
                "five_heads": "twenty-five percent",
                "other_count": "seventy-five percent",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="five_heads", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="chime", anchor="other_count", offset=0.0, gain_db=-9.5),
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
                            "revealBeats": ["five_heads", "other_count"],
                            "revealDur": 0.55,
                            "items": [
                                {
                                    "label": "Exactly 5 heads (You win)",
                                    "pct": 25,
                                    "valueLabel": "25%",
                                    "tone": "warn",
                                },
                                {
                                    "label": "Any other count (House wins)",
                                    "pct": 75,
                                    "valueLabel": "75%",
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
                                {"text": "House wins {good:75%} of the time", "bold": True, "size": 33},
                                {"text": "Why does the center miss so often?", "tone": "muted", "size": 29},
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
                "Most likely does not mean likely. "
                "Ten coins have one thousand twenty-four outcomes. "
                "Only two hundred fifty-two hit five heads: twenty-four point six percent."
            ),
            pause_after=0.35,
            keywords={
                "outcomes": "twenty-four outcomes",
                "five_bar": "twenty-four point six",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="outcomes", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="five_bar", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Why Most Likely Does Not Mean Likely"),
                    _distribution_stage(
                        title="10 Fair Coins · Heads Distribution (%)",
                        callout="C(10, 5) / 2¹⁰ = 252 / 1,024 = 24.6%",
                        highlight_indices=[3],
                        reveal_beats=[
                            "outcomes",
                            "outcomes",
                            "outcomes",
                            "five_bar",
                            "outcomes",
                            "outcomes",
                            "outcomes",
                        ],
                        reveal_dur=0.45,
                        y=365,
                        height=460,
                    ),
                    {
                        "id": "proof-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "BINOMIAL MODE TRAP",
                            "formulaBox": "C(10, 5) / 2¹⁰ = 252 / 1,024",
                            "lines": [
                                {"text": "{gold:Most likely} != {warn:likely}", "bold": True, "size": 32},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="distribution",
            scene="proof",
            style="explain",
            text=(
                "Four heads and six heads alone steal forty-one percent. "
                "You only win on the single middle bar."
            ),
            pause_after=0.40,
            keywords={
                "four_six": "forty-one percent",
                "middle": "middle bar",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="four_six", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="click", anchor="middle", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 540],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Neighbors Steal 41% of the Curve"),
                    _distribution_stage(
                        title="10 Fair Coins · Heads Distribution (%)",
                        callout="4 heads (20.5%) + 6 heads (20.5%) = 41.0%",
                        highlight_indices=[2, 4],
                        reveal_beats=[
                            None,
                            None,
                            "four_six",
                            None,
                            "four_six",
                            None,
                            None,
                        ],
                        reveal_dur=0.45,
                        y=365,
                        height=460,
                    ),
                    {
                        "id": "dist-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "SPREAD PROBABILITY",
                            "revealBeats": ["four_six", "middle"],
                            "lines": [
                                {"text": "{gold:4} & {gold:6} heads alone take {warn:41%}", "bold": True, "size": 32},
                                {"text": "You only win on the {alt:middle bar}", "size": 30},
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
                "Your exact win rate is twenty-four point six percent. "
                "The house takes seventy-five point four percent. Clear pass!"
            ),
            pause_after=0.90,
            keywords={
                "win_rate": "twenty-four point six",
                "house_rate": "seventy-five point four",
            },
            sfx=[
                SfxTrigger(kind="riser", anchor="win_rate", offset=-0.10, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="house_rate", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("Exact Answer: 24.6% vs. 75.4%"),
                    {
                        "id": "final-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 380,
                            "width": 952,
                            "revealBeats": ["win_rate", "house_rate"],
                            "revealDur": 0.50,
                            "items": [
                                {
                                    "label": "Exactly 5 heads (252/1,024)",
                                    "pct": 24.6,
                                    "valueLabel": "24.6%",
                                    "tone": "warn",
                                },
                                {
                                    "label": "Any other count (772/1,024) ✓",
                                    "pct": 75.4,
                                    "valueLabel": "75.4%",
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
                            "correctIndex": 1,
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
                "Now scale up to one hundred fair coins. "
                "Does the chance of exactly fifty heads stay near twenty-five percent, "
                "or crash below eight percent? Drop your guess below."
            ),
            pause_after=0.35,
            keywords={
                "hundred": "one hundred fair coins",
                "crash": "below eight percent",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="hundred", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="crash", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Bonus: Scale Up to 100 Coins"),
                    _coin_stage(
                        coins=["H", "T", "H", "T", "H", "T", "H", "T", "H", "T"],
                        toss_beat="hundred",
                        toss_dur=0.95,
                        bias_label="100 fair coins · exactly 50 heads = ?",
                        sim_summary="10 coins: 24.6% -> 100 coins: ???",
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
                            "revealBeats": ["hundred", "crash"],
                            "lines": [
                                {"text": "Scale up to {gold:100 fair coins}!", "bold": True, "size": 34},
                                {"text": "Near {alt:25%}, or below {warn:8%}?", "tone": "muted", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the canonical Quant #06 Ten-Coins Binomial EpisodeSpec."""
    return EPISODE
