"""Independent mathematical, financial, and algorithmic oracle verifiers for v4."""

from __future__ import annotations

from fractions import Fraction
import importlib
import math
import random
import re
from typing import Any

from interview_videos.v4.sfx import SFX_KINDS
from interview_videos.v4.voice import estimate_word_marks, find_keyword_match

DEFAULT_TRAPPING_HEIGHTS: list[int] = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
_EM_EN_DASH_RE = re.compile(r"[—–]")
_DOUBLE_HYPHEN_RE = re.compile(r"--")
_NON_COMPOUND_HYPHEN_RE = re.compile(r"(?<![A-Za-z])-|-(?![A-Za-z])")
_CLAUSE_PUNCT_SPLIT_RE = re.compile(r"[,.:;?!](?!\d)")
_SINGLE_BEAT_FIELDS: frozenset[str] = frozenset(
    {
        "beat",
        "drawBeat",
        "stampBeat",
        "alphaBeat",
        "setupBeat",
        "questionBeat",
        "morphBeat",
        "highlightBeat",
        "revealBeat",
        "pillsBeat",
        "flipBeat",
        "dimBeat",
        "tasterBeat",
        "thresholdBeat",
        "enterBeat",
        "rollBeat",
        "shakeBeat",
        "tossBeat",
        "resultBeat",
        "promptBeat",
        "optionsBeat",
        "subtitleBeat",
        "timeBeat",
        "spaceBeat",
    }
)
_LIST_BEAT_FIELDS: frozenset[str] = frozenset(
    {
        "revealBeats",
        "activeColBeats",
        "depthBeats",
        "stepBeats",
        "seriesBeats",
        "turnBeats",
    }
)


def verify_biased_card() -> Fraction:
    """Verify the biased 3-card conditional probability puzzle exactly and via Monte Carlo.

    Cards: Double-Red (RR), Mixed (RB), Double-Blue (BB), each drawn with prior 1/3.
    Biased dealer shows Red with probability 1 on RR, 3/4 on RB, and 0 on BB.
    Proves P(RR | Red) == 4/7 and fair baseline P_fair(RR | Red) == 2/3.
    """
    prior = Fraction(1, 3)

    # Biased dealer: P(Red | RR) = 1, P(Red | RB) = 3/4, P(Red | BB) = 0
    p_red_given_rr = Fraction(1, 1)
    p_red_given_rb_biased = Fraction(3, 4)
    p_red_given_bb = Fraction(0, 1)

    p_red_biased = (
        prior * p_red_given_rr
        + prior * p_red_given_rb_biased
        + prior * p_red_given_bb
    )
    p_rr_given_red_biased = (prior * p_red_given_rr) / p_red_biased
    assert p_rr_given_red_biased == Fraction(4, 7), (
        f"Expected biased P(RR | Red) == 4/7, got {p_rr_given_red_biased}"
    )

    # Fair dealer baseline: P(Red | RB) = 1/2
    p_red_given_rb_fair = Fraction(1, 2)
    p_red_fair = (
        prior * p_red_given_rr
        + prior * p_red_given_rb_fair
        + prior * p_red_given_bb
    )
    p_rr_given_red_fair = (prior * p_red_given_rr) / p_red_fair
    assert p_rr_given_red_fair == Fraction(2, 3), (
        f"Expected fair P(RR | Red) == 2/3, got {p_rr_given_red_fair}"
    )
    assert p_rr_given_red_biased < p_rr_given_red_fair

    # Seeded Monte Carlo sanity check (100,000 trials within 0.01)
    rng = random.Random(20261212)
    cards = ("RR", "RB", "BB")
    trials = 100_000
    red_shown = 0
    rr_and_red = 0
    for _ in range(trials):
        card = cards[rng.randrange(3)]
        if card == "RR":
            shown_red = True
        elif card == "RB":
            shown_red = rng.random() < 0.75
        else:
            shown_red = False

        if shown_red:
            red_shown += 1
            if card == "RR":
                rr_and_red += 1

    assert red_shown > 0
    empirical = rr_and_red / red_shown
    expected = float(p_rr_given_red_biased)
    assert abs(empirical - expected) < 0.01, (
        f"Monte Carlo P(RR | Red)={empirical:.5f} deviated from {expected:.5f}"
    )

    return p_rr_given_red_biased


def verify_put_call_parity(
    stock: int = 100,
    strike: int = 100,
    call: int = 14,
    put: int = 9,
) -> int:
    """Verify put-call parity arbitrage lock-in across all integer expiry prices S in 0..300.

    Portfolio (0% risk-free rate):
      - Sell Call:    +call today,   -max(S - strike, 0) at expiry
      - Buy Put:      -put today,    +max(strike - S, 0) at expiry
      - Buy Stock:    -stock today,  +S at expiry
      - Borrow strike:+strike today, -strike at expiry
    """
    today_cash_flow = call - put - stock + strike
    expected_arbitrage = (call - put) - (stock - strike)
    assert today_cash_flow == expected_arbitrage

    for terminal_s in range(0, 301):
        short_call_payoff = -max(terminal_s - strike, 0)
        long_put_payoff = max(strike - terminal_s, 0)
        stock_payoff = terminal_s
        loan_repayment = -strike

        expiry_cash_flow = (
            short_call_payoff + long_put_payoff + stock_payoff + loan_repayment
        )
        assert expiry_cash_flow == 0, (
            f"Non-zero expiry cash flow {expiry_cash_flow} at S={terminal_s}"
        )
        total_pnl = today_cash_flow + expiry_cash_flow
        assert total_pnl == today_cash_flow, (
            f"P&L mismatch at S={terminal_s}: got {total_pnl}, expected {today_cash_flow}"
        )

    return today_cash_flow


def trap_rain_water_two_pointer(heights: list[int]) -> int:
    """Compute trapped rain water in O(n) time and O(1) space using two pointers."""
    if len(heights) < 3:
        return 0

    left = 0
    right = len(heights) - 1
    left_max = 0
    right_max = 0
    water = 0

    while left < right:
        if heights[left] <= heights[right]:
            if heights[left] >= left_max:
                left_max = heights[left]
            else:
                water += left_max - heights[left]
            left += 1
        else:
            if heights[right] >= right_max:
                right_max = heights[right]
            else:
                water += right_max - heights[right]
            right -= 1

    return water


def trap_rain_water_brute(heights: list[int]) -> int:
    """Compute trapped rain water via O(n^2) brute-force oracle."""
    n = len(heights)
    if n < 3:
        return 0

    water = 0
    for i in range(n):
        left_max = max(heights[: i + 1])
        right_max = max(heights[i:])
        water += max(0, min(left_max, right_max) - heights[i])
    return water


def verify_trapping_rain_water(heights: list[int] | None = None) -> int:
    """Verify two-pointer Trapping Rain Water against the brute-force oracle.

    Asserts the canonical episode elevation map yields 6 and validates exact agreement
    between two-pointer and brute-force across 1,000 seeded random arrays.
    """
    default_tp = trap_rain_water_two_pointer(DEFAULT_TRAPPING_HEIGHTS)
    default_bf = trap_rain_water_brute(DEFAULT_TRAPPING_HEIGHTS)
    assert default_tp == 6 and default_bf == 6, (
        f"Canonical elevation mismatch: two_pointer={default_tp}, brute={default_bf}"
    )

    rng = random.Random(20261212)
    for trial in range(1_000):
        length = rng.randint(0, 25)
        arr = [rng.randint(0, 10) for _ in range(length)]
        tp_val = trap_rain_water_two_pointer(arr)
        bf_val = trap_rain_water_brute(arr)
        assert tp_val == bf_val, (
            f"Mismatch on random trial {trial} ({arr}): two_pointer={tp_val}, brute={bf_val}"
        )

    if heights is None:
        return default_tp

    custom_tp = trap_rain_water_two_pointer(heights)
    custom_bf = trap_rain_water_brute(heights)
    assert custom_tp == custom_bf, (
        f"Mismatch on input {heights}: two_pointer={custom_tp}, brute={custom_bf}"
    )
    return custom_tp


def trapping_rain_water_trace(heights: list[int]) -> list[dict[str, Any]]:
    """Precompute the exact deterministic two-pointer trace with 1-indexed active_lines."""
    n = len(heights)
    trapped = [0] * n
    if n < 3:
        return [
            {
                "l": 0,
                "r": max(0, n - 1),
                "l_max": heights[0] if n else 0,
                "r_max": heights[-1] if n else 0,
                "water": 0,
                "trapped_by_col": list(trapped),
                "active_lines": [12],
                "caption": "Fewer than 3 bars -> return 0",
            }
        ]

    l, r = 0, n - 1
    l_max, r_max = heights[l], heights[r]
    water = 0

    steps: list[dict[str, Any]] = [
        {
            "l": l,
            "r": r,
            "l_max": l_max,
            "r_max": r_max,
            "water": water,
            "trapped_by_col": list(trapped),
            "active_lines": [1, 2],
            "caption": f"Init L={l}, R={r}, l_max={l_max}, r_max={r_max}",
        }
    ]

    while l < r:
        if l_max <= r_max:
            l += 1
            l_max = max(l_max, heights[l])
            added = l_max - heights[l]
            trapped[l] = added
            water += added
            caption = (
                f"L->{l} (h={heights[l]}): +{added} water (total={water})"
                if added > 0
                else f"L->{l} (h={heights[l]}): new l_max={l_max}"
            )
            steps.append(
                {
                    "l": l,
                    "r": r,
                    "l_max": l_max,
                    "r_max": r_max,
                    "water": water,
                    "trapped_by_col": list(trapped),
                    "active_lines": [4, 5, 6, 7],
                    "caption": caption,
                }
            )
        else:
            r -= 1
            r_max = max(r_max, heights[r])
            added = r_max - heights[r]
            trapped[r] = added
            water += added
            caption = (
                f"R->{r} (h={heights[r]}): +{added} water (total={water})"
                if added > 0
                else f"R->{r} (h={heights[r]}): new r_max={r_max}"
            )
            steps.append(
                {
                    "l": l,
                    "r": r,
                    "l_max": l_max,
                    "r_max": r_max,
                    "water": water,
                    "trapped_by_col": list(trapped),
                    "active_lines": [8, 9, 10, 11],
                    "caption": caption,
                }
            )

    steps.append(
        {
            "l": l,
            "r": r,
            "l_max": l_max,
            "r_max": r_max,
            "water": water,
            "trapped_by_col": list(trapped),
            "active_lines": [12],
            "caption": f"L == R == {l} (height {heights[l]}) -> return {water}",
        }
    )
    return steps


def verify_three_card_posterior(cards: list[dict], answer_num: int, answer_den: int) -> Fraction:
    """P(first card | red shown) for three equally likely cards.

    Each card dict has ``p_show_red`` in 0..1. The first card is the target.
    """
    if len(cards) != 3:
        raise AssertionError(f"expected 3 cards, got {len(cards)}")
    prior = Fraction(1, 3)
    weights = []
    for card in cards:
        p = Fraction(str(card["p_show_red"]))
        if p < 0 or p > 1:
            raise AssertionError(f"p_show_red out of range: {p}")
        weights.append(prior * p)
    total = sum(weights, Fraction(0))
    if total == 0:
        raise AssertionError("red is impossible, so the conditional probability is undefined")
    posterior = weights[0] / total
    expected = Fraction(answer_num, answer_den)
    if posterior != expected:
        raise AssertionError(f"posterior {posterior} != {expected}")
    return posterior


def verify_episode_sfx_kinds(episode: Any) -> None:
    """Validate that every cue SFX trigger kind is in ``SFX_KINDS``."""
    valid = set(SFX_KINDS)
    for cue in getattr(episode, "cues", ()):
        for trig in getattr(cue, "sfx", ()):
            if trig.kind not in valid:
                raise AssertionError(
                    f"Episode {episode.slug!r} cue {cue.id!r} uses invalid SFX kind "
                    f"{trig.kind!r}; expected one of {SFX_KINDS}"
                )


def verify_script_punctuation(episode: Any) -> list[str]:
    """Check spoken script punctuation and pacing rules across an episode's cues.

    Rules:
    - No em-dash (—), en-dash (–), double-hyphen (--), or non-compound hyphen
      (any '-' not matching ``(?<=[A-Za-z])-(?=[A-Za-z])``) in any ``cue.text``.
    - No run of > 13 consecutive words without punctuation (',', '.', ':', ';', '?', '!').
    - If a cue has ``id == 'question'``, its ``pause_after`` must be >= 0.90s.
    - If a cue immediately precedes ``id == 'outro'``, its ``pause_after`` must be >= 0.75s.

    Returns a list of error strings (empty if all checks pass).
    """
    slug = getattr(episode, "slug", "<episode>")
    cues = list(getattr(episode, "cues", ()))
    errors: list[str] = []

    for idx, cue in enumerate(cues):
        text = str(getattr(cue, "text", ""))
        cue_id = str(getattr(cue, "id", f"cue_{idx}"))

        if _EM_EN_DASH_RE.search(text):
            errors.append(
                f"Episode {slug!r} cue {cue_id!r} contains disallowed em/en-dash in text: {text!r}"
            )
        if _DOUBLE_HYPHEN_RE.search(text):
            errors.append(
                f"Episode {slug!r} cue {cue_id!r} contains disallowed double-hyphen '--' in text: {text!r}"
            )
        elif _NON_COMPOUND_HYPHEN_RE.search(text):
            errors.append(
                f"Episode {slug!r} cue {cue_id!r} contains disallowed non-compound hyphen '-' in text: {text!r}"
            )

        for seg in _CLAUSE_PUNCT_SPLIT_RE.split(text):
            words = [tok for tok in seg.split() if any(ch.isalnum() for ch in tok)]
            if len(words) > 13:
                errors.append(
                    f"Episode {slug!r} cue {cue_id!r} has {len(words)} consecutive words "
                    f"without punctuation (max 13): {' '.join(words)!r}"
                )

        pause_after = float(getattr(cue, "pause_after", 0.0))
        if cue_id == "question" and pause_after < 0.90 - 1e-9:
            errors.append(
                f"Episode {slug!r} cue {cue_id!r} has pause_after={pause_after:.2f}s (must be >= 0.90s)"
            )
        if idx + 1 < len(cues) and str(getattr(cues[idx + 1], "id", "")) == "outro":
            if pause_after < 0.75 - 1e-9:
                errors.append(
                    f"Episode {slug!r} pre-outro cue {cue_id!r} has pause_after={pause_after:.2f}s "
                    f"(must be >= 0.75s)"
                )

    return errors


def assert_script_punctuation(episode: Any) -> None:
    """Raise AssertionError if ``verify_script_punctuation(episode)`` finds any violations."""
    errors = verify_script_punctuation(episode)
    if errors:
        raise AssertionError("Script punctuation/pacing check failed:\n- " + "\n- ".join(errors))


def _collect_string_beats(val: Any, field_name: str, out: list[tuple[str, str]]) -> None:
    if isinstance(val, str):
        if val.strip():
            out.append((field_name, val))
    elif isinstance(val, (list, tuple)):
        for item in val:
            _collect_string_beats(item, field_name, out)


def _collect_referenced_beats(node: Any, out: list[tuple[str, str]]) -> None:
    if isinstance(node, dict):
        for key, val in node.items():
            if key in _SINGLE_BEAT_FIELDS:
                if isinstance(val, str) and val.strip():
                    out.append((key, val))
            elif key in _LIST_BEAT_FIELDS:
                _collect_string_beats(val, key, out)
            elif isinstance(val, (dict, list, tuple)):
                _collect_referenced_beats(val, out)
    elif isinstance(node, (list, tuple)):
        for item in node:
            _collect_referenced_beats(item, out)


def verify_speech_sync(episode: Any) -> list[str]:
    """Verify every cue keyword matches cue.text and every block beat key exists in cue.keywords.

    Returns a list of error strings (empty if all speech-sync checks pass).
    """
    slug = getattr(episode, "slug", "<episode>")
    cues = list(getattr(episode, "cues", ()))
    errors: list[str] = []

    for idx, cue in enumerate(cues):
        cue_id = str(getattr(cue, "id", f"cue_{idx}"))
        text = str(getattr(cue, "text", ""))
        keywords = getattr(cue, "keywords", None) or {}
        words = estimate_word_marks(text, 10.0)

        for beat_key, needle in keywords.items():
            if find_keyword_match(words, str(needle)) is None:
                errors.append(
                    f"Episode {slug!r} cue {cue_id!r} keyword {beat_key!r} "
                    f"(needle={needle!r}) did not match cue text: {text!r}"
                )

        stage_state = getattr(cue, "stage_state", None)
        blocks = stage_state.get("blocks", []) if isinstance(stage_state, dict) else []
        referenced: list[tuple[str, str]] = []
        _collect_referenced_beats(blocks, referenced)

        for field_name, beat_key in referenced:
            if beat_key not in keywords:
                errors.append(
                    f"Episode {slug!r} cue {cue_id!r} block field {field_name!r} references "
                    f"missing beat key {beat_key!r} not in cue.keywords ({sorted(keywords.keys())})"
                )

    return errors


def assert_speech_sync(episode: Any) -> None:
    """Raise AssertionError if ``verify_speech_sync(episode)`` finds any violations."""
    errors = verify_speech_sync(episode)
    if errors:
        raise AssertionError("Speech-sync check failed:\n- " + "\n- ".join(errors))


def verify_capm(
    rf: float = 4.0,
    rm: float = 10.0,
    beta: float = 1.5,
    stock_return: float = 12.0,
) -> dict[str, Any]:
    """Verify CAPM required return, Jensen's alpha, and buy/don't-buy decision."""
    market_premium = rm - rf
    required = rf + beta * market_premium
    alpha = stock_return - required
    decision = "BUY" if alpha > 0 else "DON'T BUY"

    assert math.isfinite(required) and math.isfinite(alpha), (
        f"Non-finite CAPM result: required={required}, alpha={alpha}"
    )
    assert math.isclose(required - rf, beta * market_premium, abs_tol=1e-9)
    assert math.isclose(stock_return - required, alpha, abs_tol=1e-9)

    if (
        math.isclose(rf, 4.0, abs_tol=1e-9)
        and math.isclose(rm, 10.0, abs_tol=1e-9)
        and math.isclose(beta, 1.5, abs_tol=1e-9)
        and math.isclose(stock_return, 12.0, abs_tol=1e-9)
    ):
        assert math.isclose(required, 13.0, abs_tol=1e-9), (
            f"Expected CAPM required return 13.0%, got {required}"
        )
        assert math.isclose(alpha, -1.0, abs_tol=1e-9), (
            f"Expected alpha -1.0%, got {alpha}"
        )
        assert decision == "DON'T BUY", f"Expected DON'T BUY, got {decision}"

    return {
        "required_return": required,
        "alpha": alpha,
        "decision": decision,
        "market_premium": market_premium,
    }


def verify_hidden_cards(
    a: int = 37,
    b: int = 71,
    lo: int = 0,
    hi: int = 100,
) -> dict[str, Any]:
    """Verify Cover's random-threshold strategy beats 50% for any distinct a != b."""
    span = hi - lo
    assert span > 0 and a != b
    p_win_exact = 0.5 + 0.5 * abs(b - a) / span
    assert p_win_exact > 0.5, f"Expected P(win) > 0.5, got {p_win_exact}"

    # Verify strictly > 0.5 across arbitrary distinct pairs in (lo, hi)
    for x, y in ((1, 2), (37, 71), (10, 90), (49, 50), (0, 100)):
        assert x != y
        p = 0.5 + 0.5 * abs(y - x) / span
        assert p > 0.5, f"Expected P(win) > 0.5 for ({x}, {y}), got {p}"

    # Seeded Monte Carlo check for (a, b)
    rng = random.Random(20261215)
    trials = 50_000
    wins = 0
    for _ in range(trials):
        t = rng.uniform(lo, hi)
        if rng.random() < 0.5:
            shown, hidden = a, b
        else:
            shown, hidden = b, a
        guess_bigger = shown < t
        actual_bigger = hidden > shown
        if guess_bigger == actual_bigger:
            wins += 1

    empirical = wins / trials
    assert abs(empirical - p_win_exact) < 0.015, (
        f"Monte Carlo P(win)={empirical:.5f} deviated from {p_win_exact:.5f}"
    )
    return {
        "a": a,
        "b": b,
        "p_win_exact": round(p_win_exact, 6),
        "p_win_empirical": round(empirical, 6),
        "trials": trials,
    }


def verify_poison_bottles(bottles: int = 1000) -> dict[str, Any]:
    """Verify ceil(log2(bottles)) tasters and execute sips()/poisoned() over all bottles."""
    assert bottles >= 1, f"bottles must be >= 1, got {bottles}"
    tasters = 0 if bottles == 1 else math.ceil(math.log2(bottles))
    if bottles == 1000:
        assert tasters == 10, f"Expected 10 tasters for {bottles} bottles, got {tasters}"
    if tasters > 0:
        assert (1 << tasters) >= bottles and (1 << (tasters - 1)) < bottles

    def sips(t: int, bottle: int) -> int:
        return (bottle >> (tasters - t)) & 1

    def poisoned(sick: list[int]) -> int:
        bottle = 0
        for s in sick:
            bottle = bottle * 2 + s
        return bottle

    for true_bottle in range(bottles):
        sick_pattern = [sips(t, true_bottle) for t in range(1, tasters + 1)]
        decoded = poisoned(sick_pattern)
        assert decoded == true_bottle, (
            f"Decoded bottle {decoded} != true bottle {true_bottle}"
        )

    return {
        "bottles": bottles,
        "tasters": tasters,
        "capacity": 1 << tasters,
        "verified_all_bottles": True,
    }


def verify_episode(slug: str, *, strict_punctuation: bool = True) -> dict[str, Any]:
    """Run the independent verifier for a single flagship episode slug."""
    if slug == "finance_capm_demo":
        from interview_videos.v4.episodes import get_episode

        ep = get_episode(slug)
        verify_episode_sfx_kinds(ep)
        res = verify_capm(
            rf=float(ep.payload["rf"]),
            rm=float(ep.payload["rm"]),
            beta=float(ep.payload["beta"]),
            stock_return=float(ep.payload["stock_return"]),
        )
        assert res["decision"] == ep.payload["decision"]
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{res['decision']} (α = {res['alpha']:+.0f}%)",
            "details": res,
        }
    if slug == "quant_hidden_cards_demo":
        from interview_videos.v4.episodes import get_episode

        ep = get_episode(slug)
        verify_episode_sfx_kinds(ep)
        res = verify_hidden_cards(
            a=int(ep.payload["a"]),
            b=int(ep.payload["b"]),
            lo=int(ep.payload["lo"]),
            hi=int(ep.payload["hi"]),
        )
        return {
            "ok": True,
            "slug": slug,
            "answer": str(ep.payload["answer"]),
            "details": res,
        }
    if slug == "coding_poison_bottles_demo":
        from interview_videos.v4.episodes import get_episode

        ep = get_episode(slug)
        verify_episode_sfx_kinds(ep)
        res = verify_poison_bottles(bottles=int(ep.payload["bottles"]))
        assert res["tasters"] == int(ep.payload["answer"])
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{res['tasters']} tasters",
            "details": res,
        }
    if slug == "quant_biased_card":
        prob = verify_biased_card()
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{prob.numerator}/{prob.denominator}",
            "details": {
                "numerator": prob.numerator,
                "denominator": prob.denominator,
                "decimal": round(float(prob), 6),
                "fair_baseline": "2/3",
                "monte_carlo_trials": 100_000,
            },
        }
    if slug == "finance_sortino_demo":
        from interview_videos.v4.episodes.finance_sortino_demo import (
            EPISODE as _ep,
            verify_sortino,
        )

        verify_episode_sfx_kinds(_ep)
        details = verify_sortino(_ep.payload)
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{details['decision']} (Sortino {details['broadcom_sortino']:.2f} > {details['walmart_sortino']:.2f})",
            "details": details,
        }
    if slug == "quant_100_bulbs_demo":
        from interview_videos.v4.episodes.quant_100_bulbs_demo import (
            EPISODE as _ep,
            verify_100_bulbs,
        )

        verify_episode_sfx_kinds(_ep)
        details = verify_100_bulbs(_ep.payload)
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{details['lit_count']} bulbs",
            "details": details,
        }
    if slug == "coding_house_robber_demo":
        from interview_videos.v4.episodes.coding_house_robber_demo import (
            EPISODE as _ep,
            verify_house_robber,
        )

        verify_episode_sfx_kinds(_ep)
        details = verify_house_robber(_ep.payload)
        return {
            "ok": True,
            "slug": slug,
            "answer": f"${details['answer']}k",
            "details": details,
        }
    if slug == "finance_put_call":
        profit = verify_put_call_parity(stock=100, strike=100, call=14, put=9)
        return {
            "ok": True,
            "slug": slug,
            "answer": f"+${profit}",
            "details": {
                "locked_profit": profit,
                "stock": 100,
                "strike": 100,
                "call": 14,
                "put": 9,
                "expiry_range": [0, 300],
            },
        }
    if slug == "coding_trap_water":
        water = verify_trapping_rain_water()
        return {
            "ok": True,
            "slug": slug,
            "answer": str(water),
            "details": {
                "water": water,
                "heights": list(DEFAULT_TRAPPING_HEIGHTS),
                "random_trials": 1_000,
            },
        }
    from interview_videos.v4.episodes import get_episode

    try:
        episode = get_episode(slug)
    except KeyError as exc:
        raise ValueError(f"Unknown episode slug: {slug!r}") from exc

    try:
        mod = importlib.import_module(f"interview_videos.v4.episodes.{slug}")
    except ModuleNotFoundError:
        mod = None
    verify_payload_fn = getattr(mod, "verify_payload", None) if mod is not None else None
    if callable(verify_payload_fn):
        verify_episode_sfx_kinds(episode)
        if strict_punctuation:
            assert_script_punctuation(episode)
        assert_speech_sync(episode)
        details = verify_payload_fn(episode.payload)
        answer = (
            str(details["answer"])
            if isinstance(details, dict) and "answer" in details
            else str(episode.payload.get("answer", ""))
        )
        return {
            "ok": True,
            "slug": slug,
            "answer": answer,
            "details": details if isinstance(details, dict) else {"result": details},
        }

    if episode.track == "quant":
        payload = episode.payload
        posterior = verify_three_card_posterior(
            payload["cards"],
            int(payload["answer_num"]),
            int(payload["answer_den"]),
        )
        return {
            "ok": True,
            "slug": slug,
            "answer": f"{posterior.numerator}/{posterior.denominator}",
            "details": {},
        }
    if episode.track == "finance":
        payload = episode.payload
        profit = verify_put_call_parity(
            stock=int(payload["stock"]),
            strike=int(payload["strike"]),
            call=int(payload["call"]),
            put=int(payload["put"]),
        )
        if profit != int(payload["arb"]):
            raise AssertionError(f"arb {payload['arb']} != locked profit {profit}")
        if float(payload.get("rate", 0)) != 0:
            raise AssertionError("this template only verifies a 0% rate")
        return {"ok": True, "slug": slug, "answer": f"+${profit}", "details": {}}
    if episode.track == "coding":
        heights = list(episode.payload["heights"])
        water = verify_trapping_rain_water(heights)
        if water != int(episode.payload["answer"]):
            raise AssertionError(f"answer {episode.payload['answer']} != {water}")
        return {"ok": True, "slug": slug, "answer": str(water), "details": {"heights": heights}}
    raise ValueError(f"Unknown episode slug: {slug!r}")



def verify_all() -> dict[str, dict[str, Any]]:
    """Run independent verification across all registered flagship episodes."""
    from interview_videos.v4.episodes import EPISODES

    slugs = tuple(EPISODES.keys())
    return {slug: verify_episode(slug) for slug in slugs}
