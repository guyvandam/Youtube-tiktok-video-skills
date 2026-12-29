"""Flagship Coding Episode #01: 1,000 Bottles, 1 Poison — Binary Bitmask Solution.

Spoiler-free @algomindapp structural flow:
  1. hook & constraint: Pure OLED #000000 canvas, centered 32x32 teal bottle matrix,
     white editorial serif caption — ZERO code card, ZERO complexity pills.
  2. question: Centered matrix + giant serif '?' hero counter + centered radial countdown ring.
  3. naive: Counter races 1 -> 999 tasters ("number to beat").
  4. binary_insight: Pins "999 to beat" above 2^k, tasters 1..4 appear across top of matrix.
  5. taster_reveal: Tasters animate 4 -> 10, counter snaps to 10, complexity pills fade in,
     and sleek Python code card slides in at bottom.
  6. code_trace, answer, outro: Live decode of bottle #683 (1010101011_2), teal success
     border around the 32x32 matrix, clean non-overlapping closing caption.
"""

from __future__ import annotations

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_CODE_LINES = [
    "def sips(t, bottle, k=10):",
    "    return (bottle >> (k - 1 - t)) & 1",
    "",
    "def poisoned(sick):",
    "    bottle = 0",
    "    for s in sick:",
    "        bottle = bottle * 2 + s",
    "    return bottle",
]

# 683 in 10-bit binary is 1010101011 (0-indexed MSB-first sick positions: 0, 2, 4, 6, 8, 9)
_POISONED_BOTTLE = 683
_SICK_TASTERS_683 = [0, 2, 4, 6, 8, 9]


def _header_block(
    *,
    show_pills: bool = False,
    pills_beat: str | None = None,
) -> dict:
    props: dict = {
        "title": "1,000 Bottles, 1 Poison",
        "premise": "One is poisoned: a sip shows a day later. The party's tomorrow.",
        "timeText": "O(log n)",
        "spaceText": "O(1)",
        "showPills": show_pills,
        "x": 64,
        "y": 198,
        "width": 952,
    }
    if pills_beat:
        props["pillsBeat"] = pills_beat
        props["pillsDur"] = 0.42
    return {
        "id": "algo-header",
        "type": "algo_header",
        "props": props,
    }


def _matrix_block(
    *,
    right_callout: dict | None = None,
    compact: bool = False,
    success_border: bool = False,
    taster_count: int = 0,
    taster_from: int | None = None,
    taster_to: int | None = None,
    taster_beat: str | None = None,
    active_tasters: list[int] | None = None,
    sick_tasters: list[int] | None = None,
    highlight_cell: int = -1,
    sweep_progress: float | dict | None = None,
    show_bit_weights: bool = False,
    sip_bottle: int | None = None,
    sip_beam_p: float | dict | None = None,
    bit_mask_taster: int | dict | None = None,
    bit_mask_p: float | dict | None = None,
    halving_step: float | dict | None = None,
    target_bottle: int | None = None,
    target_lock_p: float | dict | None = None,
    dim_tasters_from: int | None = None,
    ambient_mode: str = "",
) -> dict:
    props: dict = {
        "rows": 32,
        "cols": 32,
        "totalCount": 1000,
        "highlightCell": highlight_cell,
        "tasterCount": taster_count,
        "activeTasters": active_tasters or [],
        "sickTasters": sick_tasters or [],
        "rightCallout": right_callout,
        "compact": compact,
        "successBorder": success_border,
        "showBitWeights": show_bit_weights,
        "ambientMode": ambient_mode,
        "x": 64,
        "y": 396,
        "width": 952,
        "height": 495 if compact else 520,
    }
    if sweep_progress is not None:
        props["sweepProgress"] = sweep_progress
    if sip_bottle is not None:
        props["sipBottle"] = sip_bottle
    if sip_beam_p is not None:
        props["sipBeamP"] = sip_beam_p
    if bit_mask_taster is not None:
        props["bitMaskTaster"] = bit_mask_taster
    if bit_mask_p is not None:
        props["bitMaskP"] = bit_mask_p
    if halving_step is not None:
        props["halvingStep"] = halving_step
    if target_bottle is not None:
        props["targetBottle"] = target_bottle
    if target_lock_p is not None:
        props["targetLockP"] = target_lock_p
    if dim_tasters_from is not None:
        props["dimTastersFrom"] = dim_tasters_from
    if taster_from is not None and taster_to is not None:
        props["tasterFrom"] = taster_from
        props["tasterTo"] = taster_to
        props["tasterDur"] = 0.95
        if taster_beat:
            props["tasterBeat"] = taster_beat
    return {
        "id": "matrix-grid",
        "type": "matrix_grid",
        "props": props,
    }


def _hero_counter_block(
    *,
    value: str | int | dict,
    unit: str = "tasters",
    beat_anchor: str = "",
    sub_strip: str = "",
    accent: str = "#FFFFFF",
    enable_pause_ring: bool = False,
) -> dict:
    return {
        "id": "algo-hero-counter",
        "type": "algo_hero_counter",
        "props": {
            "value": value,
            "unit": unit,
            "beatAnchor": beat_anchor,
            "subStrip": sub_strip,
            "accent": accent,
            "enablePauseRing": enable_pause_ring,
            "x": 64,
            "y": 940,
            "width": 952,
            "height": 340,
        },
    }


def _caption_block(
    text: str,
    *,
    badge: str = "",
    code_visible: bool = False,
) -> dict:
    return {
        "id": "synced-caption",
        "type": "synced_caption",
        "props": {
            "text": text,
            "badge": badge,
            "font": "serif",
            "fontSize": 33 if code_visible else 34,
            "x": 64,
            "y": 935 if code_visible else 1340,
            "width": 952,
            "height": 70,
        },
    }


def _code_block(
    *,
    active_lines: list[int] | None = None,
    active_line_beats: list[dict] | None = None,
    vars_map: dict | None = None,
    enter_beat: str | None = None,
) -> dict:
    props: dict = {
        "lines": _CODE_LINES,
        "activeLines": active_lines or [],
        "revealMap": {},
        "vars": vars_map or {},
        "title": "poison_bottles.py",
        "x": 64,
        "y": 1020,
        "width": 952,
        "height": 430,
    }
    if active_line_beats:
        props["activeLineBeats"] = active_line_beats
    if enter_beat:
        props["enterBeat"] = enter_beat
        props["enterDur"] = 0.45
    return {
        "id": "mystery-code",
        "type": "mystery_code",
        "props": props,
    }


EPISODE = EpisodeSpec(
    slug="coding_poison_bottles_demo",
    track="coding",
    title="1,000 Bottles, 1 Poison",
    badge="LeetCode / Algo #01",
    has_host=False,
    host_persona=None,
    payload={
        "bottles": 1000,
        "answer": 10,
        "example_bottle": _POISONED_BOTTLE,
        "code_lines": _CODE_LINES,
        "persistent_blocks": [
            _header_block(show_pills=False),
        ],
        "cover_blocks": [
            _header_block(show_pills=False),
            _matrix_block(right_callout=None, compact=False),
            _hero_counter_block(value="?", unit="tasters"),
            _caption_block(
                "How few tasters do you need to find the {warn:poison?}",
                code_visible=False,
            ),
        ],
    },
    cover={
        "hook": "1,000 bottles. 1 poison. How many tasters?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Apple says that if you can solve this poison-bottle puzzle, "
                "you can work with us. "
                "One of a thousand wine bottles is poisoned."
            ),
            pause_after=0.25,
            keywords={"poisoned": "poisoned"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="poisoned", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(right_callout=None, compact=False, ambient_mode="wave"),
                    _hero_counter_block(
                        value="1,000",
                        unit="bottles · {warn:1 poisoned}",
                    ),
                    _caption_block(
                        "A king has a thousand bottles of wine. One is {warn:poisoned.}",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="constraint",
            scene="constraint",
            style="explain",
            text="One sip is fatal, and symptoms show up twenty-four hours later. You get just one round.",
            pause_after=0.25,
            keywords={"twenty": "twenty-four"},
            sfx=[
                SfxTrigger(kind="click", anchor="twenty", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(right_callout=None, compact=False, ambient_mode="ripple"),
                    _hero_counter_block(
                        value="24h",
                        unit="1 round before the banquet",
                        sub_strip="1 sip → {warn:sick} · 24 hours later · 1 round only",
                        accent="#F87171",
                    ),
                    _caption_block(
                        "A sip shows up {warn:one day later} — and the party is tomorrow.",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="question",
            scene="question",
            style="explain",
            text="With one round before the party, how few tasters guarantee finding the poison?",
            pause_after=1.05,
            keywords={"few": "few"},
            sfx=[
                SfxTrigger(kind="pop", anchor="few", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(right_callout=None, compact=False, ambient_mode="breathe"),
                    _hero_counter_block(
                        value="?",
                        unit="tasters",
                        accent="#FFFFFF",
                        enable_pause_ring=False,
                    ),
                    _caption_block(
                        "How few tasters do you need to find the {warn:poison?}",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="pause_cta",
            scene="pause_cta",
            style="explain",
            text="Pause and think.",
            pause_after=2.50,
            sfx=[
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.20, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=0.85, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=1.50, gain_db=-11.0),
                SfxTrigger(kind="tick", anchor="speech_end", offset=2.15, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(right_callout=None, compact=False, ambient_mode="breathe"),
                    _hero_counter_block(
                        value="?",
                        unit="tasters",
                        accent="#FFFFFF",
                        enable_pause_ring=True,
                    ),
                    _caption_block(
                        "How few tasters do you need to find the {warn:poison?}",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="naive",
            scene="naive",
            style="explain",
            text="One bottle per taster takes nine hundred ninety-nine tasters. That's the number to beat.",
            pause_after=0.25,
            keywords={"beat": "beat"},
            sfx=[
                SfxTrigger(kind="thud", anchor="beat", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(
                        right_callout=None,
                        compact=False,
                        sweep_progress={"from": 0.0, "to": 1.0, "start": 0.12, "dur": 2.35, "linear": True},
                    ),
                    _hero_counter_block(
                        value={"from": 1, "to": 999, "start": 0.12, "dur": 2.35, "linear": True, "round": True},
                        unit="tasters",
                        accent="#F87171",
                    ),
                    _caption_block(
                        "Testing one by one takes {warn:999 tasters} — the number to beat.",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="binary_insight",
            scene="binary_insight",
            style="explain",
            text=(
                "Use binary! Label ten tasters five twelve down to one. "
                "Bottle one hundred goes to tasters four, five, and eight. "
                "Each taster splits the grid in stripes."
            ),
            pause_after=0.25,
            keywords={"hundred": "hundred", "stripes": "stripes"},
            sfx=[
                SfxTrigger(kind="draw", anchor="hundred", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="stripes", offset=0.0, gain_db=-10.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=False),
                    _matrix_block(
                        right_callout=None,
                        compact=False,
                        taster_count=10,
                        show_bit_weights=True,
                        sip_bottle=100,
                        sip_beam_p={"from": 0.0, "to": 1.0, "beat": "hundred", "start": 1.6, "dur": 1.05},
                        bit_mask_taster=10,
                        bit_mask_p={"from": 0.0, "to": 1.0, "beat": "stripes", "start": 6.4, "dur": 0.45},
                    ),
                    _hero_counter_block(
                        beat_anchor="999 to beat",
                        value="2ᵏ",
                        unit="bottles for k tasters",
                        sub_strip="#100 = {gold:64 + 32 + 4} → tasters {gold:4, 5, 8}",
                        accent="#38BDF8",
                    ),
                    _caption_block(
                        "Each taster is {alt:1 binary bit} — slicing {gold:1,000 bottles} in half.",
                        code_visible=False,
                    ),
                ],
            },
        ),
        CueSpec(
            id="taster_reveal",
            scene="taster_reveal",
            style="twist",
            text=(
                "Two to the ten is one thousand twenty-four, covering every bottle with just ten tasters! "
                "Taster T sips when bit T is one."
            ),
            pause_after=0.25,
            keywords={"ten": "ten"},
            sfx=[
                SfxTrigger(kind="chime", anchor="ten", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=True, pills_beat="ten"),
                    _matrix_block(
                        compact=True,
                        taster_count=10,
                        show_bit_weights=True,
                        bit_mask_taster=10,
                        bit_mask_p=1.0,
                        right_callout={
                            "kicker": "999 TO BEAT",
                            "bigText": "{gold:10}",
                            "bigSize": 78,
                            "subText": "ONLY 10 TASTERS",
                            "monoText": "2^10 = 1,024",
                            "tone": "gold",
                        },
                    ),
                    _caption_block(
                        "Only {gold:10 tasters!} 2¹⁰ = 1,024 ≥ 1,000.",
                        code_visible=True,
                    ),
                    _code_block(
                        active_lines=[1, 2],
                        vars_map={"tasters": 10, "states": 1024},
                        enter_beat="ten",
                    ),
                ],
            },
        ),
        CueSpec(
            id="code_trace",
            scene="code_trace",
            style="explain",
            text=(
                "Tomorrow, sick tasters are ones and healthy are zeros. "
                "Every bit cuts the suspects in half, straight to bottle six hundred eighty-three."
            ),
            pause_after=0.25,
            keywords={"half": "half", "six": "six"},
            sfx=[
                SfxTrigger(kind="click", anchor="half", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="pop", anchor="six", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=True),
                    _matrix_block(
                        compact=True,
                        taster_count=10,
                        sick_tasters=_SICK_TASTERS_683,
                        halving_step={"from": 0.0, "to": 10.0, "start": 0.35, "dur": 5.6, "linear": True},
                        target_bottle=_POISONED_BOTTLE,
                        highlight_cell=_POISONED_BOTTLE,
                        right_callout={
                            "kicker": "SUSPECTS",
                            "bigText": "1,000",
                            "bigSize": 66,
                            "subText": "HALVING EACH BIT",
                            "monoText": "__________₂",
                            "tone": "warn",
                            "liveSuspects": True,
                        },
                    ),
                    _caption_block(
                        "Sick bits {gold:1010101011₂} halve suspects → {warn:#683.}",
                        code_visible=True,
                    ),
                    _code_block(
                        active_lines=[4, 5],
                        active_line_beats=[
                            {"at": 0.4, "lines": [4, 5]},
                            {"at": 1.6, "lines": [6, 7]},
                            {"at": 6.2, "lines": [8]},
                        ],
                        vars_map={"tasters": 10, "bits": "1010101011", "bottle": 683},
                    ),
                ],
            },
        ),
        CueSpec(
            id="answer",
            scene="answer",
            style="twist",
            text=(
                "Five twelve plus one twenty-eight, thirty-two, eight, two, and one is six eighty-three. "
                "That is O of log N time, and O of one space."
            ),
            pause_after=0.90,
            keywords={"six": "six"},
            sfx=[
                SfxTrigger(kind="chime", anchor="six", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=True),
                    _matrix_block(
                        right_callout=None,
                        compact=True,
                        success_border=True,
                        taster_count=10,
                        sick_tasters=_SICK_TASTERS_683,
                        highlight_cell=_POISONED_BOTTLE,
                        target_lock_p={"from": 0.0, "to": 1.0, "start": 0.05, "dur": 0.55},
                    ),
                    _caption_block(
                        "512 + 128 + 32 + 8 + 2 + 1 = {warn:#683} · {gold:10 tasters}",
                        code_visible=True,
                    ),
                    _code_block(
                        active_lines=[2, 7, 8],
                        vars_map={"tasters": 10, "states": 1024, "bottle": 683},
                    ),
                ],
            },
        ),
        CueSpec(
            id="outro",
            scene="outro",
            style="outro",
            text="Party in two days? You only need seven tasters. Follow and comment how!",
            pause_after=0.35,
            keywords={"seven": "seven"},
            sfx=[
                SfxTrigger(kind="pop", anchor="seven", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "blocks": [
                    _header_block(show_pills=True),
                    _matrix_block(
                        right_callout=None,
                        compact=True,
                        success_border=True,
                        taster_count=10,
                        sick_tasters=_SICK_TASTERS_683,
                        highlight_cell=_POISONED_BOTTLE,
                        target_lock_p=1.0,
                        dim_tasters_from=8,
                    ),
                    _caption_block(
                        "Party in 2 days? Only {gold:7 tasters} — comment how!",
                        badge="BONUS",
                        code_visible=True,
                    ),
                    _code_block(
                        active_lines=[2, 8],
                        vars_map={"days": 2, "tasters": 7, "base": "3⁷ = 2,187"},
                    ),
                ],
            },
        ),
    ],
)
