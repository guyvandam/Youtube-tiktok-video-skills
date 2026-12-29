"""Pivot-man host test variant of Quant #06 (Alternating Coin Flips)."""

from __future__ import annotations

from dataclasses import replace

from interview_videos.v4.episodes.quant_first_heads_turn_demo import (
    EPISODE as _BASE_EPISODE,
    verify_payload,
)


def build_episode():
    return replace(
        _BASE_EPISODE,
        slug="quant_pivot_test_demo",
        host_persona="pivot_quant",
    )


EPISODE = build_episode()

__all__ = ["EPISODE", "build_episode", "verify_payload"]
