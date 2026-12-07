import math
from collections.abc import Callable

from quack_rl.engine import GameState

MARGIN_SCALE = 40.0
"""Points of margin that give the full reward of `margin_reward` (+1 or -1).

Measured with ruleset v2.3: 800 games, 50 for each ordered pair of the three preset bots
(`PRESET_BOTS`) and `bot:random` (16 pairs, chance seeds 0 to 49, seats alternating). The final
margin (own points minus the other seat's) had mean -0.1 and standard deviation 20.8; its absolute
value had median 12, 90th percentile 35, 95th percentile 39, 99th percentile 46 and maximum 53.
So 40 points is about the 95th percentile: almost all margins stay inside (-1, 1).
"""

TANH_MARGIN_SCALE = 15.0
"""Points of margin that give `tanh(1)` (about 0.76) in `margin_tanh_reward`.

Source: the bot baseline tournament (`seats.parquet`). Between presets the median margin is 7
and the 95th percentile 20. With 15 a median margin gets about 0.44 and a
95th-percentile margin about 0.87, so the reward still tells small margins apart and saturates
smoothly for large ones (spec `docs/specs/2026-12-07-reward-and-gamma-arms.md`, "Why 15 in R1").
"""


def _margin(final_state: GameState, seat: str) -> int:
    """Own points minus the best other seat's points."""
    own = final_state.players[seat].points
    other = max(p.points for s, p in final_state.players.items() if s != seat)
    return own - other


def reward(final_state: GameState, seat: str) -> float:
    """+1 for more points than the other seat, -1 for fewer, 0 for equal points."""
    margin = _margin(final_state, seat)
    return float((margin > 0) - (margin < 0))


def margin_reward(final_state: GameState, seat: str) -> float:
    """Own points minus the best other seat's points, divided by `MARGIN_SCALE`, in [-1, 1]."""
    return max(-1.0, min(1.0, _margin(final_state, seat) / MARGIN_SCALE))


def margin_tanh_reward(final_state: GameState, seat: str) -> float:
    """`tanh(margin / TANH_MARGIN_SCALE)`, in [-1, 1]; equal points give 0."""
    return math.tanh(_margin(final_state, seat) / TANH_MARGIN_SCALE)


def win_margin_reward(final_state: GameState, seat: str) -> float:
    """Half the win/loss reward plus half the clipped margin reward, in [-1, 1].

    `0.5 * reward + 0.5 * margin_reward`; equal points give 0 (a draw is not a half win).
    """
    return 0.5 * reward(final_state, seat) + 0.5 * margin_reward(final_state, seat)


REWARDS: dict[str, Callable[[GameState, str], float]] = {
    "win_loss": reward,
    "margin": margin_reward,
    "margin_tanh": margin_tanh_reward,
    "win_margin": win_margin_reward,
}
