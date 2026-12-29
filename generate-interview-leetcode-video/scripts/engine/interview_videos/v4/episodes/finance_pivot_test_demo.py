"""Pivot-man host test variant of Finance #06 (Why Positive Convexity Always Wins)."""

from __future__ import annotations

from dataclasses import replace

from interview_videos.v4.episodes.finance_bond_convexity_demo import (
    EPISODE as _BASE_EPISODE,
    verify_payload,
)


def build_episode():
    return replace(
        _BASE_EPISODE,
        slug="finance_pivot_test_demo",
        host_persona="pivot_finance",
    )


EPISODE = build_episode()

__all__ = ["EPISODE", "build_episode", "verify_payload"]
