"""Isolation and import tests for interview_videos.v4."""

from __future__ import annotations

import ast
import importlib
from pathlib import Path
import sys
import types

import pytest

from interview_videos.v4.idea_log import fingerprint_episode
from interview_videos.v4.schema import CueSpec, EpisodeSpec
from interview_videos.v4.verify import (
    assert_script_punctuation,
    assert_speech_sync,
    verify_capm,
    verify_episode,
    verify_poison_bottles,
    verify_script_punctuation,
    verify_speech_sync,
)
from interview_videos.v4.voice import estimate_word_marks, find_keyword_match, resolve_sub_beats

V4_ROOT = Path(__file__).resolve().parents[1]


def test_v4_package_imports_cleanly():
    for mod_name in (
        "interview_videos.v4",
        "interview_videos.v4.schema",
        "interview_videos.v4.sfx",
        "interview_videos.v4.voice",
        "interview_videos.v4.audio_mix",
        "interview_videos.v4.verify",
        "interview_videos.v4.renderer",
        "interview_videos.v4.cli",
        "interview_videos.v4.idea_log",
        "interview_videos.v4.episodes",
    ):
        mod = importlib.import_module(mod_name)
        assert mod is not None


def test_no_v4_python_file_imports_v3():
    offenders: list[str] = []
    for py_file in sorted(V4_ROOT.rglob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "interview_videos.v3" or alias.name.startswith("interview_videos.v3."):
                        offenders.append(f"{py_file.relative_to(V4_ROOT)}:{node.lineno} -> {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module == "interview_videos.v3" or module.startswith("interview_videos.v3."):
                    offenders.append(f"{py_file.relative_to(V4_ROOT)}:{node.lineno} -> {module}")
    assert not offenders, f"v4 files must not import interview_videos.v3: {offenders}"


def test_v4_assets_and_idea_log_exist():
    assert (V4_ROOT / "idea_log.json").is_file()
    assert (V4_ROOT / "stage" / "index.html").is_file()
    fonts_dir = V4_ROOT / "assets" / "fonts"
    assert fonts_dir.is_dir()
    assert any(fonts_dir.glob("*.ttf"))


def _make_dummy_episode(cues: list[CueSpec], slug: str = "dummy_test_ep") -> EpisodeSpec:
    return EpisodeSpec(
        slug=slug,
        track="finance",
        title="Dummy Test",
        badge="TESTCO · MEDIUM",
        has_host=False,
        host_persona=None,
        cues=cues,
        payload={"answer": "42"},
    )


def test_verify_script_punctuation_rules():
    clean_ep = _make_dummy_episode(
        [
            CueSpec(
                id="question",
                scene="hook",
                text="Is this risk-free trade-off worth a one-year lockup?",
                style="hook",
                pause_after=0.95,
            ),
            CueSpec(
                id="explain",
                scene="step",
                text="Count downside-only variance, then divide by the excess return.",
                style="explain",
                pause_after=0.80,
            ),
            CueSpec(
                id="outro",
                scene="outro",
                text="Comment your answer below.",
                style="outro",
                pause_after=0.40,
            ),
        ]
    )
    assert verify_script_punctuation(clean_ep) == []
    assert_script_punctuation(clean_ep)

    # Rejects em-dash, en-dash, double-hyphen, and spaced hyphen
    for bad_text in (
        "Wait — check the denominator.",
        "Wait – check the denominator.",
        "Wait -- check the denominator.",
        "Wait - check the denominator.",
    ):
        ep = _make_dummy_episode(
            [CueSpec(id="step1", scene="step", text=bad_text, style="explain", pause_after=0.3)]
        )
        errs = verify_script_punctuation(ep)
        assert errs, f"Expected punctuation error for {bad_text!r}"
        with pytest.raises(AssertionError):
            assert_script_punctuation(ep)

    # Rejects > 13 consecutive words without punctuation
    long_run = "One two three four five six seven eight nine ten eleven twelve thirteen fourteen."
    ep_long = _make_dummy_episode(
        [CueSpec(id="step1", scene="step", text=long_run, style="explain", pause_after=0.3)]
    )
    errs_long = verify_script_punctuation(ep_long)
    assert any("14 consecutive words" in e for e in errs_long)

    # Exactly 13 consecutive words is allowed
    ok_run = "One two three four five six seven eight nine ten eleven twelve thirteen."
    ep_ok_run = _make_dummy_episode(
        [CueSpec(id="step1", scene="step", text=ok_run, style="explain", pause_after=0.3)]
    )
    assert verify_script_punctuation(ep_ok_run) == []

    # Enforces question pause_after >= 0.90 and pre-outro pause_after >= 0.75
    ep_short_pauses = _make_dummy_episode(
        [
            CueSpec(id="question", scene="hook", text="Short pause?", style="hook", pause_after=0.50),
            CueSpec(id="explain", scene="step", text="Almost done.", style="explain", pause_after=0.40),
            CueSpec(id="outro", scene="outro", text="What do you think?", style="outro", pause_after=0.30),
        ]
    )
    pause_errs = verify_script_punctuation(ep_short_pauses)
    assert len(pause_errs) == 2


def test_pluggable_verify_episode_and_parameterized_oracles(monkeypatch):
    # Parameterized verify_capm works for arbitrary inputs and keeps default passing
    default_capm = verify_capm()
    assert default_capm["decision"] == "DON'T BUY"
    custom_capm = verify_capm(rf=3.0, rm=9.0, beta=1.0, stock_return=11.0)
    assert custom_capm["required_return"] == pytest.approx(9.0)
    assert custom_capm["alpha"] == pytest.approx(2.0)
    assert custom_capm["decision"] == "BUY"

    # Parameterized verify_poison_bottles works for arbitrary inputs and keeps default passing
    assert verify_poison_bottles(1000)["tasters"] == 10
    assert verify_poison_bottles(16)["tasters"] == 4
    assert verify_poison_bottles(1)["tasters"] == 0

    # Pluggable verify_payload dispatch in verify_episode
    from interview_videos.v4 import episodes as episodes_mod

    slug = "finance_pluggable_unit_test"
    ep = _make_dummy_episode(
        [
            CueSpec(id="question", scene="hook", text="Clean risk-free question?", style="hook", pause_after=0.95),
            CueSpec(id="body", scene="step", text="Answer is forty two.", style="explain", pause_after=0.80),
            CueSpec(id="outro", scene="outro", text="Try the bonus.", style="outro", pause_after=0.30),
        ],
        slug=slug,
    )
    fake_mod = types.ModuleType(f"interview_videos.v4.episodes.{slug}")
    fake_mod.verify_payload = lambda payload: {"answer": payload["answer"], "checked": True}

    monkeypatch.setitem(episodes_mod.EPISODES, slug, ep)
    monkeypatch.setitem(sys.modules, f"interview_videos.v4.episodes.{slug}", fake_mod)

    res = verify_episode(slug)
    assert res["ok"] is True
    assert res["answer"] == "42"
    assert res["details"]["checked"] is True


def test_fingerprint_episode():
    assert (
        fingerprint_episode("Finance", "Waterfall Bridge", "EV vs Equity")
        == "finance:waterfall_bridge:ev_vs_equity"
    )
    assert (
        fingerprint_episode("  quant ", "Bayes-Tree", "Biased/Coin 3x")
        == "quant:bayes_tree:biased_coin_3x"
    )
    with pytest.raises(ValueError):
        fingerprint_episode("finance", "   ", "ev_vs_equity")


def test_find_keyword_match_blocks_short_substring_false_positives():
    words = estimate_word_marks("Every investor never checks inside first.", 10.0)
    # 2-char needles must NOT greedily substring-match inside longer unrelated words
    assert find_keyword_match(words, "ev") is None
    assert find_keyword_match(words, "in") is None
    assert resolve_sub_beats(words, {"ev_hit": "ev", "in_hit": "in"}) == {
        "ev_hit": 0.0,
        "in_hit": 0.0,
    }

    # Exact short token DOES match
    ev_words = estimate_word_marks("Compute EV in one step.", 10.0)
    ev_t = find_keyword_match(ev_words, "ev")
    in_t = find_keyword_match(ev_words, "in")
    assert ev_t is not None and ev_t > 0.0
    assert in_t is not None and in_t > ev_t

    # 4+ char substring fallback still works
    assert find_keyword_match(words, "invest") is not None


def test_verify_speech_sync_catches_errors_and_passes_clean_episode():
    # (a) Misspelled cue.keywords needle absent from cue.text
    ep_misspelled = _make_dummy_episode(
        [
            CueSpec(
                id="step1",
                scene="step",
                text="Enterprise value equals market cap plus net debt.",
                style="explain",
                pause_after=0.5,
                keywords={"debt_beat": "debtt"},
                stage_state={"blocks": [{"type": "callout", "beat": "debt_beat"}]},
            )
        ]
    )
    errs_misspelled = verify_speech_sync(ep_misspelled)
    assert any("debtt" in e and "did not match" in e for e in errs_misspelled)
    with pytest.raises(AssertionError):
        assert_speech_sync(ep_misspelled)

    # (b) Block revealBeats key missing from cue.keywords
    ep_missing_beat = _make_dummy_episode(
        [
            CueSpec(
                id="step2",
                scene="step",
                text="First add debt, then subtract cash.",
                style="explain",
                pause_after=0.5,
                keywords={"add_debt": "add debt"},
                stage_state={
                    "blocks": [
                        {
                            "type": "bridge",
                            "revealBeats": [None, 0.2, "add_debt", "sub_cash"],
                        }
                    ]
                },
            )
        ]
    )
    errs_missing = verify_speech_sync(ep_missing_beat)
    assert any("revealBeats" in e and "sub_cash" in e for e in errs_missing)
    with pytest.raises(AssertionError):
        assert_speech_sync(ep_missing_beat)

    # (c) Short 2-char needle "ev" does NOT falsely match "every"
    ep_short_needle = _make_dummy_episode(
        [
            CueSpec(
                id="step3",
                scene="step",
                text="Every buyer pays the full enterprise price.",
                style="explain",
                pause_after=0.5,
                keywords={"ev_beat": "ev"},
                stage_state={"blocks": [{"type": "badge", "stampBeat": "ev_beat"}]},
            )
        ]
    )
    errs_short = verify_speech_sync(ep_short_needle)
    assert any("ev_beat" in e and "did not match" in e for e in errs_short)

    # (d) Clean beat-synced episode passes (including numeric/None offsets and nested blocks)
    ep_clean = _make_dummy_episode(
        [
            CueSpec(
                id="step4",
                scene="step",
                text="Compute EV by adding debt, then subtracting cash.",
                style="explain",
                pause_after=0.5,
                keywords={
                    "ev": "EV",
                    "debt": "debt",
                    "cash": "cash",
                },
                stage_state={
                    "blocks": [
                        {
                            "type": "bridge",
                            "enterBeat": None,
                            "drawBeat": 0.0,
                            "revealBeats": ["ev", "debt", "cash", None, 0.5],
                            "children": [
                                {"stampBeat": "cash", "highlightBeat": "ev"},
                            ],
                        }
                    ]
                },
            )
        ]
    )
    assert verify_speech_sync(ep_clean) == []
    assert_speech_sync(ep_clean)


def test_verify_speech_sync_checks_new_trial_and_motion_beat_fields():
    # Missing rollBeat, shakeBeat, tossBeat, resultBeat, turnBeats, and trials[*].beat are all caught
    ep_missing = _make_dummy_episode(
        [
            CueSpec(
                id="trial",
                scene="trial",
                text="Roll one hits fours. Roll two hits twos.",
                style="twist",
                pause_after=0.4,
                keywords={"roll1": "Roll one"},
                stage_state={
                    "blocks": [
                        {
                            "type": "dice_row",
                            "props": {
                                "rollBeat": "missing_roll",
                                "shakeBeat": "missing_shake",
                                "tossBeat": "missing_toss",
                                "resultBeat": "missing_result",
                                "turnBeats": ["roll1", "missing_turn"],
                                "trials": [
                                    {"beat": "roll1", "dice": [4, 2, 4, 6]},
                                    {"beat": "missing_trial2", "dice": [2, 5, 2, 1]},
                                ],
                            },
                        }
                    ]
                },
            )
        ]
    )
    errs = verify_speech_sync(ep_missing)
    joined = "\n".join(errs)
    for expected_missing in (
        "missing_roll",
        "missing_shake",
        "missing_toss",
        "missing_result",
        "missing_turn",
        "missing_trial2",
    ):
        assert expected_missing in joined, f"Expected {expected_missing!r} in speech-sync errors: {errs}"

    # Clean multi-trial episode passes
    ep_ok = _make_dummy_episode(
        [
            CueSpec(
                id="trial",
                scene="trial",
                text="Roll one lands on fours. Roll two lands on twos.",
                style="twist",
                pause_after=0.4,
                keywords={"r1": "Roll one", "r2": "Roll two", "fours": "fours", "twos": "twos"},
                stage_state={
                    "blocks": [
                        {
                            "type": "dice_row",
                            "props": {
                                "rollBeat": "r1",
                                "resultBeat": "fours",
                                "turnBeats": ["r1", "r2"],
                                "trials": [
                                    {"beat": "r1", "dice": [4, 2, 4, 6]},
                                    {"beat": "r2", "dice": [2, 5, 2, 1]},
                                ],
                            },
                        }
                    ]
                },
            )
        ]
    )
    assert verify_speech_sync(ep_ok) == []

    # Verify quant_four_dice_match_demo uses multi-trial sync cleanly
    from interview_videos.v4.episodes.quant_four_dice_match_demo import EPISODE as dice_ep

    assert verify_speech_sync(dice_ep) == []
    assert verify_script_punctuation(dice_ep) == []
    trial_cue = next(c for c in dice_ep.cues if c.id == "trial")
    dice_block = next(b for b in trial_cue.stage_state["blocks"] if b["type"] == "dice_row")
    assert dice_block["props"]["initialScoreboard"]["rightScore"] == 0
    assert len(dice_block["props"]["trials"]) == 2
    assert dice_block["props"]["trials"][0]["dice"] == [4, 2, 4, 6]
    assert dice_block["props"]["trials"][0]["scoreboard"]["rightScore"] == 1
    assert dice_block["props"]["trials"][1]["dice"] == [2, 5, 2, 1]
    assert dice_block["props"]["trials"][1]["scoreboard"]["rightScore"] == 2
