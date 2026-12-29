"""Flagship Quant Episode #06: Alternating Coin Flips — First Heads Wins (First-Step Recursion)."""

from __future__ import annotations

from fractions import Fraction
import random
from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_OPTIONS: list[str] = ["1/2 (50%)", "2/3 (67%)", "3/4 (75%)"]

_BASE_SLOTS: list[dict[str, Any]] = [
    {"turn": 1, "player": "YOU", "state": "?"},
    {"turn": 2, "player": "ME", "state": "?"},
    {"turn": 3, "player": "YOU", "state": "?", "arrow": True},
]

_RECURSION_ROWS: list[dict[str, Any]] = [
    {"tokens": ["H"], "outcome": "You win immediately", "equation": "1/2", "tone": "good"},
    {"tokens": ["T", "H"], "outcome": "I win on turn 2", "equation": "1/4", "tone": "warn"},
    {"tokens": ["T", "T"], "outcome": "Game restarts!", "equation": "1/4 · P", "tone": "alt"},
]

_BIASED_ROWS: list[dict[str, Any]] = [
    {"tokens": ["H"], "outcome": "You win immediately", "equation": "0.60", "tone": "good"},
    {"tokens": ["T", "H"], "outcome": "I win on turn 2", "equation": "0.40 × 0.60", "tone": "warn"},
    {"tokens": ["T", "T"], "outcome": "Game restarts!", "equation": "0.16 · P", "tone": "alt"},
]


def _quant_header(subtitle: str = "", *, subtitle_beat: str | None = None) -> dict[str, Any]:
    props: dict[str, Any] = {
        "label": "Quant interview",
        "number": "#06",
        "subtitle": subtitle,
        "y": 196,
        "x": 60,
        "width": 960,
    }
    if subtitle_beat is not None:
        props["subtitleBeat"] = subtitle_beat
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": props,
    }


def _turn_stage(
    *,
    slots: list[dict[str, Any]] | None = None,
    turn_beats: list[str | None] | None = None,
    turn_dur: float = 0.55,
    rows: list[dict[str, Any]] | None = None,
    reveal_beats: list[str] | None = None,
    reveal_dur: float = 0.42,
    scoreboard: dict[str, Any] | None = None,
    initial_scoreboard: dict[str, Any] | None = None,
    trials: list[dict[str, Any]] | None = None,
    trial_dur: float | None = None,
    bias_pct: int = 50,
    morph_bias_pct: int | None = None,
    morph_beat: str | None = None,
    morph_dur: float = 0.95,
    y: int = 365,
    height: int = 470,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "slots": [dict(s) for s in (slots if slots is not None else _BASE_SLOTS)],
        "biasPct": bias_pct,
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if turn_beats is not None:
        props["turnBeats"] = list(turn_beats)
        props["turnDur"] = turn_dur
    if rows is not None:
        props["rows"] = [dict(r) for r in rows]
    if reveal_beats is not None:
        props["revealBeats"] = list(reveal_beats)
        props["revealDur"] = reveal_dur
    if scoreboard is not None:
        props["scoreboard"] = dict(scoreboard)
    if initial_scoreboard is not None:
        props["initialScoreboard"] = dict(initial_scoreboard)
    if trials is not None:
        props["trials"] = [dict(tr) for tr in trials]
    if trial_dur is not None:
        props["trialDur"] = trial_dur
    if morph_bias_pct is not None:
        props["morphBiasPct"] = morph_bias_pct
    if morph_beat is not None:
        props["morphBeat"] = morph_beat
        props["morphDur"] = morph_dur
    return {
        "id": "turn-stage",
        "type": "turn_sequence",
        "props": props,
    }


def _simulate_first_heads(p_heads: float, trials: int, seed: int) -> float:
    """Simulate alternating coin flips where Player 1 goes first and first Heads wins."""
    rng = random.Random(seed)
    p1_wins = 0
    for _ in range(trials):
        turn = 0
        while True:
            if rng.random() < p_heads:
                if turn == 0:
                    p1_wins += 1
                break
            turn ^= 1
    return p1_wins / trials


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify exact fair (2/3) & biased 60% (5/7) first-mover win probabilities + 100k MC."""
    p_fair = Fraction(1, 2)
    q_fair = Fraction(1, 1) - p_fair
    win_fair = p_fair / (Fraction(1, 1) - q_fair * q_fair)
    assert win_fair == Fraction(2, 3), f"Expected 2/3, got {win_fair}"
    assert p_fair + (q_fair * q_fair) * win_fair == win_fair

    p_biased = Fraction(3, 5)
    q_biased = Fraction(1, 1) - p_biased
    win_biased = p_biased / (Fraction(1, 1) - q_biased * q_biased)
    assert win_biased == Fraction(5, 7), f"Expected 5/7, got {win_biased}"
    assert p_biased + (q_biased * q_biased) * win_biased == win_biased

    trials = 100_000
    mc_fair = _simulate_first_heads(float(p_fair), trials, seed=20261228)
    mc_biased = _simulate_first_heads(float(p_biased), trials, seed=20261229)

    exact_fair = float(win_fair)
    exact_biased = float(win_biased)
    assert abs(mc_fair - exact_fair) <= 0.005, (
        f"Fair Monte Carlo {mc_fair:.5f} deviated from exact {exact_fair:.5f} by > 0.5%"
    )
    assert abs(mc_biased - exact_biased) <= 0.005, (
        f"Biased Monte Carlo {mc_biased:.5f} deviated from exact {exact_biased:.5f} by > 0.5%"
    )

    if payload:
        if "exact_fair_win" in payload:
            assert str(payload["exact_fair_win"]) == "2/3"
        if "exact_biased_win" in payload:
            assert str(payload["exact_biased_win"]) == "5/7"
        if "answer" in payload:
            assert str(payload["answer"]) == "2/3 (67%)"

    return {
        "exact_fair_win": f"{win_fair.numerator}/{win_fair.denominator}",
        "exact_fair_win_pct": round(exact_fair * 100.0, 2),
        "exact_biased_win": f"{win_biased.numerator}/{win_biased.denominator}",
        "exact_biased_win_pct": round(exact_biased * 100.0, 2),
        "monte_carlo_trials": trials,
        "mc_fair_win_pct": round(mc_fair * 100.0, 2),
        "mc_biased_win_pct": round(mc_biased * 100.0, 2),
        "answer": "2/3 (67%)",
    }


EPISODE = EpisodeSpec(
    slug="quant_first_heads_turn_demo",
    track="quant",
    title="Alternating Coin Flips: First Heads Wins",
    badge="Quant interview #06",
    has_host=True,
    host_persona="quant",
    payload={
        "episode_number": "#06",
        "archetype": "first_step_recursion",
        "fair_heads_pct": 50,
        "biased_heads_pct": 60,
        "exact_fair_win": "2/3",
        "exact_biased_win": "5/7",
        "fair_win_pct": 66.67,
        "biased_win_pct": 71.43,
        "answer": "2/3 (67%)",
        "options": list(_OPTIONS),
        "correct_index": 1,
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 560],
        },
        "cover_blocks": [
            _quant_header("Fair coin · First Heads wins · You go first"),
            _turn_stage(slots=_BASE_SLOTS, rows=[], bias_pct=50, y=365, height=450),
            {
                "id": "quant-choices",
                "type": "choice_pills",
                "props": {
                    "prompt": "Your chance of winning?",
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
        "hook": "Take turns flipping a fair coin. First Heads wins. You go first: what is your win %?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Citadel says that if you can solve this coin game, "
                "you can work with us."
            ),
            pause_after=0.25,
            keywords={"coin_game": "coin game"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="coin_game", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Fair coin · Citadel quant test"),
                    _turn_stage(slots=_BASE_SLOTS, rows=[], bias_pct=50, y=365, height=450),
                    {
                        "id": "hook-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "CITADEL CHALLENGE",
                            "revealBeats": ["coin_game", "coin_game"],
                            "lines": [
                                {"text": "Can you solve {gold:Citadel's} coin game?", "bold": True, "size": 34},
                                {"text": "Intuition {warn:fails} on the very first flip", "size": 30},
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
                "You and I take turns flipping a fair coin. "
                "First person to flip heads wins. You go first. "
                "What is your exact chance of winning?"
            ),
            pause_after=1.05,
            keywords={
                "heads": "flip heads",
                "first": "go first",
                "chance": "chance of winning",
            },
            sfx=[
                SfxTrigger(kind="pop", anchor="heads", offset=0.0, gain_db=-11.0),
                SfxTrigger(kind="pop", anchor="chance", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header(
                        "First to flip Heads wins · You go first",
                        subtitle_beat="heads",
                    ),
                    _turn_stage(slots=_BASE_SLOTS, rows=[], bias_pct=50, y=365, height=450),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Your chance of winning?",
                            "promptBeat": "chance",
                            "optionsBeat": "chance",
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
            text="Pause, and lock your answer.",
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
                    _quant_header("First to flip Heads wins · You go first"),
                    _turn_stage(slots=_BASE_SLOTS, rows=[], bias_pct=50, y=365, height=450),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Your chance of winning?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "pauseText": "Pause & lock your answer",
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
                "Let's play two games. Game one: you flip heads, you win. "
                "Game two: tails, then I flip heads. One all."
            ),
            pause_after=0.40,
            keywords={
                "game1": "Game one",
                "win1": "you flip heads",
                "game2": "Game two",
                "win2": "I flip heads",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="game1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="win1", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="game2", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="win2", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "surprised",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Live Games · You vs. Me"),
                    _turn_stage(
                        slots=_BASE_SLOTS,
                        rows=[],
                        initial_scoreboard={
                            "leftName": "You",
                            "leftScore": 0,
                            "rightName": "Me",
                            "rightScore": 0,
                        },
                        trial_dur=1.10,
                        trials=[
                            {
                                "beat": "game1",
                                "slots": [
                                    {"turn": 1, "player": "YOU", "state": "H", "winner": True},
                                    {"turn": 2, "player": "ME", "state": "—", "dim": True},
                                    {"turn": 3, "player": "YOU", "state": "—", "dim": True, "arrow": True},
                                ],
                                "outcomeBanner": {
                                    "text": "YOU FLIP HEADS → YOU WIN!",
                                    "tone": "good",
                                },
                                "scoreboard": {
                                    "leftName": "You",
                                    "leftScore": 1,
                                    "rightName": "Me",
                                    "rightScore": 0,
                                },
                            },
                            {
                                "beat": "game2",
                                "slots": [
                                    {"turn": 1, "player": "YOU", "state": "T"},
                                    {"turn": 2, "player": "ME", "state": "H", "winner": True},
                                    {"turn": 3, "player": "YOU", "state": "—", "dim": True, "arrow": True},
                                ],
                                "outcomeBanner": {
                                    "text": "TAILS, THEN HEADS → I WIN!",
                                    "tone": "warn",
                                },
                                "scoreboard": {
                                    "leftName": "You",
                                    "leftScore": 1,
                                    "rightName": "Me",
                                    "rightScore": 1,
                                },
                            },
                        ],
                        bias_pct=50,
                        y=365,
                        height=450,
                    ),
                    {
                        "id": "trial-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "LIVE TRIAL",
                            "revealBeats": ["win1", "win2"],
                            "lines": [
                                {"text": "Game 1: {gold:H} on turn 1 -> {good:You win!}", "bold": True, "size": 32},
                                {"text": "Game 2: {alt:T} then {warn:H} -> {warn:I tie 1-1}", "size": 30},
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
                "Simulate one thousand games. Going first wins sixty-seven percent. "
                "Going second wins just thirty-three percent!"
            ),
            pause_after=0.45,
            keywords={
                "first_wins": "sixty-seven percent",
                "second_wins": "thirty-three percent",
            },
            sfx=[
                SfxTrigger(kind="draw", anchor="first_wins", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="chime", anchor="second_wins", offset=0.0, gain_db=-9.5),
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
                            "revealBeats": ["first_wins", "second_wins"],
                            "revealDur": 0.55,
                            "items": [
                                {
                                    "label": "You go first (Player 1)",
                                    "pct": 67,
                                    "valueLabel": "67%",
                                    "tone": "good",
                                },
                                {
                                    "label": "I go second (Player 2)",
                                    "pct": 33,
                                    "valueLabel": "33%",
                                    "tone": "warn",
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
                                {"text": "Going first wins {good:twice} as often", "bold": True, "size": 33},
                                {"text": "Now let's prove why in three lines", "tone": "muted", "size": 29},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="recursion",
            scene="proof",
            style="explain",
            text=(
                "Call your win chance P. Heads first: half the time, you win. "
                "Tails then heads: one quarter, you lose. "
                "Two tails: one quarter, game restarts!"
            ),
            pause_after=0.40,
            keywords={
                "case_h": "Heads first",
                "case_th": "Tails then heads",
                "case_tt": "Two tails",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="case_h", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="click", anchor="case_th", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="case_tt", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 620],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("First-Step Recursion: Two Flips Tell All"),
                    _turn_stage(
                        slots=[
                            {"turn": 1, "player": "YOU", "state": "T"},
                            {"turn": 2, "player": "ME", "state": "T"},
                            {"turn": 3, "player": "YOU", "state": "?", "arrow": True},
                        ],
                        turn_beats=["case_th", "case_tt", None],
                        turn_dur=0.52,
                        rows=_RECURSION_ROWS,
                        reveal_beats=["case_h", "case_th", "case_tt"],
                        reveal_dur=0.42,
                        bias_pct=50,
                        y=365,
                        height=470,
                    ),
                    {
                        "id": "recursion-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "FIRST-STEP RECURSION",
                            "formulaBox": "P = 1/2 + (1/4) P",
                            "lines": [
                                {"text": "After {alt:T, T}, the game {gold:restarts}!", "bold": True, "size": 31},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="algebra",
            scene="proof",
            style="explain",
            text=(
                "So P equals one half, plus one quarter P. "
                "Subtract one quarter P: three quarters of P equals one half."
            ),
            pause_after=0.35,
            keywords={
                "eq": "one half",
                "sub": "three quarters",
            },
            sfx=[
                SfxTrigger(kind="click", anchor="eq", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="sub", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [640, 1080],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Solve the Recursion in One Line"),
                    _turn_stage(
                        slots=[
                            {"turn": 1, "player": "YOU", "state": "T"},
                            {"turn": 2, "player": "ME", "state": "T"},
                            {"turn": 3, "player": "YOU", "state": "?", "arrow": True},
                        ],
                        rows=_RECURSION_ROWS,
                        bias_pct=50,
                        y=365,
                        height=470,
                    ),
                    {
                        "id": "algebra-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 970,
                            "width": 590,
                            "badge": "ONE-LINE SOLVE",
                            "formulaBox": "(3/4) P = 1/2  =>  P = 2/3",
                            "revealBeats": ["eq", "sub"],
                            "lines": [
                                {"text": "P = {good:1/2} + {alt:1/4} P", "bold": True, "size": 32},
                                {"text": "Subtract {alt:1/4} P -> {gold:3/4 P = 1/2}", "size": 30},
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
                "Divide by three quarters: P equals two-thirds, "
                "or sixty-six point seven percent. Massive first-mover edge!"
            ),
            pause_after=0.90,
            keywords={
                "two_thirds": "two-thirds",
                "pct": "sixty-six point seven",
            },
            sfx=[
                SfxTrigger(kind="riser", anchor="two_thirds", offset=-0.10, gain_db=-11.5),
                SfxTrigger(kind="chime", anchor="pct", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1060],
                },
                "blocks": [
                    _quant_header("Exact Answer: 2/3 (66.7%)"),
                    {
                        "id": "final-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 380,
                            "width": 952,
                            "revealBeats": ["two_thirds", "pct"],
                            "revealDur": 0.50,
                            "items": [
                                {
                                    "label": "You go first (2/3) ✓",
                                    "pct": 66.7,
                                    "valueLabel": "66.7%",
                                    "tone": "good",
                                },
                                {
                                    "label": "I go second (1/3)",
                                    "pct": 33.3,
                                    "valueLabel": "33.3%",
                                    "tone": "warn",
                                },
                            ],
                        },
                    },
                    {
                        "id": "quant-choices-final",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Your chance of winning?",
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
                "Now, make it a biased coin that lands heads sixty percent of the time. "
                "What is your new chance of winning if you go first? "
                "Drop your answer below."
            ),
            pause_after=0.35,
            keywords={"sixty": "sixty percent"},
            sfx=[
                SfxTrigger(kind="pop", anchor="sixty", offset=0.0, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 560],
                },
                "blocks": [
                    _quant_header("Bonus: Biased 60% Heads Coin"),
                    _turn_stage(
                        slots=_BASE_SLOTS,
                        rows=_BIASED_ROWS,
                        bias_pct=50,
                        morph_bias_pct=60,
                        morph_beat="sixty",
                        morph_dur=0.95,
                        y=365,
                        height=470,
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
                                {"text": "Coin now lands {gold:60% Heads}!", "bold": True, "size": 34},
                                {"text": "What is your new {good:first-mover} win %?", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)


def build_episode() -> EpisodeSpec:
    """Return the canonical Quant #06 Alternating Coin Flips EpisodeSpec."""
    return EPISODE
