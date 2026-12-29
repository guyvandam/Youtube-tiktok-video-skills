"""Flagship Quant Episode #03: The 3x3x3 Painted Cube."""

from __future__ import annotations

from typing import Any

from interview_videos.v4.schema import CueSpec, EpisodeSpec, SfxTrigger

_OPTIONS: list[str] = ["8 cubes", "12 cubes", "6 cubes"]


def _quant_header(subtitle: str = "") -> dict[str, Any]:
    return {
        "id": "quant-header",
        "type": "quant_header",
        "props": {
            "label": "Quant interview",
            "number": "#03",
            "subtitle": subtitle,
            "y": 196,
            "x": 60,
            "width": 960,
        },
    }


def _painted_cube(
    *,
    explode_p: float | dict[str, Any] = 0.0,
    highlight_category: str = "all",
    scale_to_n: int | None = None,
    scale_p: float | dict[str, Any] = 0.0,
    y: int = 345,
    height: int = 610,
) -> dict[str, Any]:
    props: dict[str, Any] = {
        "size": 3,
        "paintedColor": "#EF5B5B",
        "coreColor": "#E2E8F0",
        "explodeP": explode_p,
        "highlightCategory": highlight_category,
        "x": 64,
        "y": y,
        "width": 952,
        "height": height,
    }
    if scale_to_n is not None:
        props["scaleToN"] = scale_to_n
        props["scaleP"] = scale_p
    return {
        "id": "painted-cube",
        "type": "isometric_cube",
        "props": props,
    }


def verify_payload(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verify the 3x3x3 Painted Cube counts and the 10x10x10 zero-face bonus."""
    size = int(payload.get("size", 3)) if payload else 3
    assert size == 3, f"Expected 3x3x3 cube, got {size}"

    counts = {0: 0, 1: 0, 2: 0, 3: 0}
    for ix in range(size):
        for iy in range(size):
            for iz in range(size):
                painted_faces = (
                    (1 if ix in (0, size - 1) else 0)
                    + (1 if iy in (0, size - 1) else 0)
                    + (1 if iz in (0, size - 1) else 0)
                )
                counts[painted_faces] += 1

    three_face_count = counts[3]
    two_face_count = counts[2]
    one_face_count = counts[1]
    zero_face_count = counts[0]
    total_cubes = three_face_count + two_face_count + one_face_count + zero_face_count

    assert three_face_count == 8, f"Expected 8 corners, got {three_face_count}"
    assert two_face_count == 12, f"Expected 12 edges, got {two_face_count}"
    assert one_face_count == 6, f"Expected 6 face centers, got {one_face_count}"
    assert zero_face_count == 1, f"Expected 1 core cube, got {zero_face_count}"
    assert 8 + 12 + 6 + 1 == 27 and total_cubes == 27

    bonus_n = int(payload.get("bonus_n", 10)) if payload else 10
    bonus_zero_face_count = (bonus_n - 2) ** 3
    assert (10 - 2) ** 3 == 512
    assert bonus_n == 10 and bonus_zero_face_count == 512

    if payload:
        if "two_face_count" in payload:
            assert int(payload["two_face_count"]) == 12
        if "total_cubes" in payload:
            assert int(payload["total_cubes"]) == 27
        if "bonus_zero_face_count" in payload:
            assert int(payload["bonus_zero_face_count"]) == 512
        if "answer" in payload:
            assert str(payload["answer"]) == "12 cubes"

    return {
        "size": size,
        "total_cubes": total_cubes,
        "three_face_count": three_face_count,
        "two_face_count": two_face_count,
        "one_face_count": one_face_count,
        "zero_face_count": zero_face_count,
        "bonus_n": bonus_n,
        "bonus_zero_face_count": bonus_zero_face_count,
        "answer": "12 cubes",
    }


EPISODE = EpisodeSpec(
    slug="quant_painted_cube_demo",
    track="quant",
    title="The 3×3×3 Painted Cube",
    badge="Quant interview #03",
    has_host=True,
    host_persona="quant",
    payload={
        "episode_number": "#03",
        "size": 3,
        "total_cubes": 27,
        "three_face_count": 8,
        "two_face_count": 12,
        "one_face_count": 6,
        "zero_face_count": 1,
        "bonus_n": 10,
        "bonus_zero_face_count": 512,
        "answer": "12 cubes",
        "options": list(_OPTIONS),
        "correct_index": 1,
        "cover_host": {
            "x": 215,
            "expression": "thinking",
            "pointTarget": [540, 560],
        },
        "cover_blocks": [
            _quant_header("Painted red outside, sliced into 27 cubes"),
            _painted_cube(explode_p=0.65, highlight_category="all"),
            {
                "id": "quant-choices",
                "type": "choice_pills",
                "props": {
                    "prompt": "Exactly 2 painted faces?",
                    "options": list(_OPTIONS),
                    "x": 415,
                    "y": 1035,
                    "width": 590,
                    "inPause": False,
                },
            },
        ],
    },
    cover={
        "hook": "3×3×3 painted cube. How many have 2 red faces?",
    },
    cues=[
        CueSpec(
            id="hook",
            scene="hook",
            style="hook",
            text=(
                "Two Sigma says that if you can't solve this painted cube puzzle, "
                "you don't have a place with us."
            ),
            pause_after=0.25,
            keywords={"cube": "cube"},
            sfx=[
                SfxTrigger(kind="whoosh", offset=0.0, gain_db=-12.0),
                SfxTrigger(kind="pop", anchor="cube", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 580],
                },
                "blocks": [
                    _quant_header("A solid 3×3×3 wooden cube"),
                    _painted_cube(explode_p=0.0, highlight_category="all"),
                    {
                        "id": "hook-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "TWO SIGMA PUZZLE",
                            "lines": [
                                {"text": "Solid {gold:3×3×3} wooden cube", "bold": True, "size": 34},
                                {"text": "Painted bright {warn:red} on all 6 sides", "size": 30},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="setup",
            scene="hook",
            style="explain",
            text=(
                "You paint a solid three-by-three wooden cube bright red. "
                "Then you slice it into twenty-seven identical unit cubes."
            ),
            pause_after=0.30,
            keywords={"slice": "slice"},
            sfx=[
                SfxTrigger(kind="whoosh", anchor="slice", offset=-0.05, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 580],
                },
                "blocks": [
                    _quant_header("Sliced into 27 identical unit cubes"),
                    _painted_cube(
                        explode_p={"from": 0.0, "to": 0.72, "beat": "slice", "dur": 1.05},
                        highlight_category="all",
                    ),
                    {
                        "id": "setup-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "THE SLICE",
                            "lines": [
                                {"text": "3 × 3 × 3 = {gold:27 unit cubes}", "bold": True, "size": 34},
                                {"text": "Only the outer skin has {warn:red paint}", "size": 30},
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
            text="Out of all twenty-seven small pieces, how many have exactly two painted faces?",
            pause_after=1.05,
            keywords={"two": "two"},
            sfx=[
                SfxTrigger(kind="pop", anchor="two", offset=0.0, gain_db=-11.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "thinking",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("27 unit cubes total"),
                    _painted_cube(explode_p=0.72, highlight_category="all"),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Exactly 2 painted faces?",
                            "options": list(_OPTIONS),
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
            text="Pause, and drop your guess.",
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
                    _quant_header("27 unit cubes total"),
                    _painted_cube(explode_p=0.72, highlight_category="all"),
                    {
                        "id": "quant-choices",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Exactly 2 painted faces?",
                            "options": list(_OPTIONS),
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "pauseText": "Pause & drop your guess",
                            "pauseSeconds": 3,
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="corners",
            scene="corners",
            style="explain",
            text=(
                "Don't count blindly. Group pieces by position instead. "
                "A cube has eight corners, and each sits on three outside faces. "
                "That gives eight cubes with three red faces."
            ),
            pause_after=0.45,
            keywords={"eight": "eight", "three": "three"},
            sfx=[
                SfxTrigger(kind="click", anchor="eight", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="pop", anchor="three", offset=0.0, gain_db=-10.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 520],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Step 1: Count the Corners"),
                    _painted_cube(explode_p=0.75, highlight_category="corners"),
                    {
                        "id": "corners-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "CORNERS · 3 FACES",
                            "lines": [
                                {"text": "Corners: {warn:8 cubes} · {gold:3 red faces}", "bold": True, "size": 32},
                                {"text": "Too many painted faces — not our target", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="edges",
            scene="edges",
            style="twist",
            text=(
                "Now check the twelve edges. Between every pair of corners, "
                "one middle edge cube touches two outside faces. "
                "That means twelve cubes have exactly two painted faces!"
            ),
            pause_after=0.50,
            keywords={"edges": "edges", "twelve": "twelve"},
            sfx=[
                SfxTrigger(kind="draw", anchor="edges", offset=0.0, gain_db=-10.0),
                SfxTrigger(kind="chime", anchor="twelve", offset=0.0, gain_db=-9.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 580],
                    "pointerStick": True,
                },
                "blocks": [
                    _quant_header("Step 2: Count the Middle Edges"),
                    _painted_cube(explode_p=0.75, highlight_category="edges"),
                    {
                        "id": "edges-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1035,
                            "width": 590,
                            "badge": "EDGES · 2 FACES",
                            "lines": [
                                {"text": "Edges: {good:12 cubes} · {gold:2 red faces ✓}", "bold": True, "size": 32},
                                {"text": "1 middle piece on each of the 12 edges", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
        CueSpec(
            id="centers_core",
            scene="centers_core",
            style="explain",
            text=(
                "Let's verify the rest. Six face centers get one red face, "
                "and one hidden core cube stays unpainted. "
                "Eight, plus twelve, plus six, plus one equals twenty-seven."
            ),
            pause_after=0.50,
            keywords={"core": "core", "twenty": "twenty-seven"},
            sfx=[
                SfxTrigger(kind="pop", anchor="core", offset=0.0, gain_db=-10.5),
                SfxTrigger(kind="riser", anchor="twenty", offset=-0.15, gain_db=-11.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "neutral",
                    "pointTarget": [540, 600],
                },
                "blocks": [
                    _quant_header("Step 3: Sanity Check All 27"),
                    _painted_cube(explode_p=0.85, highlight_category="core"),
                    {
                        "id": "core-callout",
                        "type": "host_callout",
                        "props": {
                            "x": 415,
                            "y": 1030,
                            "width": 590,
                            "badge": "SANITY CHECK",
                            "formulaBox": "8 + 12 + 6 + 1 = 27",
                            "lines": [
                                {"text": "{alt:6} face centers (1 red) · {gold:1} core (0 red)", "bold": True, "size": 29},
                                {"text": "Every single unit cube accounted for!", "tone": "muted", "size": 28},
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
            text="So the answer is twelve cubes, one for each edge of the cube.",
            pause_after=0.90,
            keywords={"twelve": "twelve"},
            sfx=[
                SfxTrigger(kind="chime", anchor="twelve", offset=0.0, gain_db=-8.5),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [640, 1110],
                },
                "blocks": [
                    _quant_header("Final Answer"),
                    {
                        "id": "cube-bars",
                        "type": "comparison_bars",
                        "props": {
                            "x": 64,
                            "y": 360,
                            "width": 952,
                            "items": [
                                {"label": "3 faces (corners)", "pct": 30, "valueLabel": "8 cubes", "tone": "warn"},
                                {"label": "2 faces (edges) ✓", "pct": 44, "valueLabel": "12 cubes", "tone": "good"},
                                {"label": "1 face (centers)", "pct": 22, "valueLabel": "6 cubes", "tone": "alt"},
                                {"label": "0 faces (hidden core)", "pct": 4, "valueLabel": "1 cube", "tone": "gold"},
                            ],
                        },
                    },
                    {
                        "id": "quant-choices-final",
                        "type": "choice_pills",
                        "props": {
                            "prompt": "Exactly 2 painted faces?",
                            "options": list(_OPTIONS),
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
                "Now, scale the cube to ten by ten by ten. "
                "Out of one thousand pieces, how many have zero painted faces? "
                "Comment your answer."
            ),
            pause_after=0.35,
            sfx=[
                SfxTrigger(kind="pop", offset=0.05, gain_db=-12.0),
            ],
            stage_state={
                "host": {
                    "x": 215,
                    "expression": "smug",
                    "pointTarget": [540, 580],
                },
                "blocks": [
                    _quant_header("Bonus: 10×10×10 Cube"),
                    _painted_cube(
                        explode_p=0.0,
                        highlight_category="all",
                        scale_to_n=10,
                        scale_p={"from": 0.0, "to": 1.0, "start": 0.2, "dur": 1.2},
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
                                {"text": "10×10×10: how many have 0 red faces?", "tone": "muted", "size": 28},
                            ],
                        },
                    },
                ],
            },
        ),
    ],
)
