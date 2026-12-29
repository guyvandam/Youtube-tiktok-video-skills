"""Registry of Interview Videos v4 episode specifications."""

from __future__ import annotations

from interview_videos.v4.episodes.coding_coin_change_demo import (
    EPISODE as CODING_COIN_CHANGE_DEMO,
)
from interview_videos.v4.episodes.coding_container_most_water_demo import (
    EPISODE as CODING_CONTAINER_MOST_WATER_DEMO,
)
from interview_videos.v4.episodes.coding_house_robber_demo import (
    EPISODE as CODING_HOUSE_ROBBER_DEMO,
)
from interview_videos.v4.episodes.coding_jump_game_demo import (
    EPISODE as CODING_JUMP_GAME_DEMO,
)
from interview_videos.v4.episodes.coding_poison_bottles_demo import (
    EPISODE as CODING_POISON_BOTTLES_DEMO,
)
from interview_videos.v4.episodes.coding_trapping_rain_water_demo import (
    EPISODE as CODING_TRAPPING_RAIN_WATER_DEMO,
)
from interview_videos.v4.episodes.finance_bond_convexity_demo import (
    EPISODE as FINANCE_BOND_CONVEXITY_DEMO,
)
from interview_videos.v4.episodes.finance_capm_demo import (
    EPISODE as FINANCE_CAPM_DEMO,
)
from interview_videos.v4.episodes.finance_depreciation_3stmt_demo import (
    EPISODE as FINANCE_DEPRECIATION_3STMT_DEMO,
)
from interview_videos.v4.episodes.finance_ev_bridge_demo import (
    EPISODE as FINANCE_EV_BRIDGE_DEMO,
)
from interview_videos.v4.episodes.finance_pivot_test_demo import (
    EPISODE as FINANCE_PIVOT_TEST_DEMO,
)
from interview_videos.v4.episodes.finance_put_call_parity_demo import (
    EPISODE as FINANCE_PUT_CALL_PARITY_DEMO,
)
from interview_videos.v4.episodes.finance_sortino_demo import (
    EPISODE as FINANCE_SORTINO_DEMO,
)
from interview_videos.v4.episodes.quant_100_bulbs_demo import (
    EPISODE as QUANT_100_BULBS_DEMO,
)
from interview_videos.v4.episodes.quant_first_heads_turn_demo import (
    EPISODE as QUANT_FIRST_HEADS_TURN_DEMO,
)
from interview_videos.v4.episodes.quant_four_dice_match_demo import (
    EPISODE as QUANT_FOUR_DICE_MATCH_DEMO,
)
from interview_videos.v4.episodes.quant_hidden_cards_demo import (
    EPISODE as QUANT_HIDDEN_CARDS_DEMO,
)
from interview_videos.v4.episodes.quant_painted_cube_demo import (
    EPISODE as QUANT_PAINTED_CUBE_DEMO,
)
from interview_videos.v4.episodes.quant_pivot_test_demo import (
    EPISODE as QUANT_PIVOT_TEST_DEMO,
)
from interview_videos.v4.episodes.quant_ten_coins_demo import (
    EPISODE as QUANT_TEN_COINS_DEMO,
)
from interview_videos.v4.schema import EpisodeSpec

EPISODES: dict[str, EpisodeSpec] = {
    FINANCE_CAPM_DEMO.slug: FINANCE_CAPM_DEMO,
    FINANCE_SORTINO_DEMO.slug: FINANCE_SORTINO_DEMO,
    FINANCE_EV_BRIDGE_DEMO.slug: FINANCE_EV_BRIDGE_DEMO,
    FINANCE_DEPRECIATION_3STMT_DEMO.slug: FINANCE_DEPRECIATION_3STMT_DEMO,
    FINANCE_PUT_CALL_PARITY_DEMO.slug: FINANCE_PUT_CALL_PARITY_DEMO,
    FINANCE_BOND_CONVEXITY_DEMO.slug: FINANCE_BOND_CONVEXITY_DEMO,
    FINANCE_PIVOT_TEST_DEMO.slug: FINANCE_PIVOT_TEST_DEMO,
    QUANT_HIDDEN_CARDS_DEMO.slug: QUANT_HIDDEN_CARDS_DEMO,
    QUANT_100_BULBS_DEMO.slug: QUANT_100_BULBS_DEMO,
    QUANT_PAINTED_CUBE_DEMO.slug: QUANT_PAINTED_CUBE_DEMO,
    QUANT_FOUR_DICE_MATCH_DEMO.slug: QUANT_FOUR_DICE_MATCH_DEMO,
    QUANT_TEN_COINS_DEMO.slug: QUANT_TEN_COINS_DEMO,
    QUANT_FIRST_HEADS_TURN_DEMO.slug: QUANT_FIRST_HEADS_TURN_DEMO,
    QUANT_PIVOT_TEST_DEMO.slug: QUANT_PIVOT_TEST_DEMO,
    CODING_POISON_BOTTLES_DEMO.slug: CODING_POISON_BOTTLES_DEMO,
    CODING_HOUSE_ROBBER_DEMO.slug: CODING_HOUSE_ROBBER_DEMO,
    CODING_COIN_CHANGE_DEMO.slug: CODING_COIN_CHANGE_DEMO,
    CODING_JUMP_GAME_DEMO.slug: CODING_JUMP_GAME_DEMO,
    CODING_TRAPPING_RAIN_WATER_DEMO.slug: CODING_TRAPPING_RAIN_WATER_DEMO,
    CODING_CONTAINER_MOST_WATER_DEMO.slug: CODING_CONTAINER_MOST_WATER_DEMO,
}


def get_episode(slug: str) -> EpisodeSpec:
    """Return the EpisodeSpec registered under ``slug`` or raise KeyError."""
    if slug not in EPISODES:
        known = ", ".join(sorted(EPISODES)) or "(none)"
        raise KeyError(f"Unknown episode slug {slug!r}; expected one of: {known}")
    return EPISODES[slug]


__all__ = ["EPISODES", "get_episode"]
