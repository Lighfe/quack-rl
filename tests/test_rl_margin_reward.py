"""Tests for the point-margin reward (`quack_rl.rl.reward`)."""

import math
from types import SimpleNamespace

from quack_rl.rl.reward import (
    MARGIN_SCALE,
    REWARDS,
    TANH_MARGIN_SCALE,
    margin_reward,
    margin_tanh_reward,
    reward,
    win_margin_reward,
)


def state(p1: int, p2: int) -> SimpleNamespace:
    """A stand-in final state: only `players[seat].points` is read."""
    return SimpleNamespace(
        players={"p1": SimpleNamespace(points=p1), "p2": SimpleNamespace(points=p2)}
    )


def test_equal_points_give_zero():
    assert margin_reward(state(40, 40), "p1") == 0.0
    assert margin_reward(state(40, 40), "p2") == 0.0


def test_ahead_is_positive_and_behind_is_negative():
    assert margin_reward(state(50, 40), "p1") > 0
    assert margin_reward(state(50, 40), "p2") < 0
    assert margin_reward(state(50, 40), "p1") == -margin_reward(state(50, 40), "p2")


def test_margin_is_scaled():
    assert margin_reward(state(45, 40), "p1") == min(1.0, 5 / MARGIN_SCALE)


def test_huge_margins_are_clipped():
    assert margin_reward(state(1000, 0), "p1") == 1.0
    assert margin_reward(state(0, 1000), "p1") == -1.0
    for p1, p2 in ((1000, 0), (0, 1000)):
        assert -1.0 <= margin_reward(state(p1, p2), "p1") <= 1.0


def test_rewards_table():
    assert REWARDS == {
        "win_loss": reward,
        "margin": margin_reward,
        "margin_tanh": margin_tanh_reward,
        "win_margin": win_margin_reward,
    }


# --- margin_tanh and win_margin ----------------------------------------------------------------


def test_scales():
    assert TANH_MARGIN_SCALE == 15.0
    assert MARGIN_SCALE == 40.0


def test_new_rewards_give_zero_for_a_draw():
    for fn in (margin_tanh_reward, win_margin_reward):
        assert fn(state(40, 40), "p1") == 0.0
        assert fn(state(40, 40), "p2") == 0.0


def test_margin_tanh_of_a_15_point_lead_and_deficit():
    assert margin_tanh_reward(state(55, 40), "p1") == math.tanh(1)
    assert margin_tanh_reward(state(55, 40), "p2") == -math.tanh(1)
    assert margin_tanh_reward(state(40, 55), "p1") == -math.tanh(1)


def test_win_margin_of_60_vs_40():
    assert win_margin_reward(state(60, 40), "p1") == 0.75
    assert win_margin_reward(state(40, 60), "p1") == -0.75
    assert win_margin_reward(state(60, 40), "p2") == -0.75


def test_new_rewards_of_huge_margins():
    assert win_margin_reward(state(1000, 0), "p1") == 1.0
    assert win_margin_reward(state(0, 1000), "p1") == -1.0
    for p1, p2 in ((1000, 0), (0, 1000)):
        assert -1.0 <= margin_tanh_reward(state(p1, p2), "p1") <= 1.0
    assert margin_tanh_reward(state(1000, 0), "p1") > 0.99
    assert margin_tanh_reward(state(0, 1000), "p1") < -0.99


def test_new_rewards_use_the_best_other_seat():
    three = SimpleNamespace(
        players={
            "p1": SimpleNamespace(points=50),
            "p2": SimpleNamespace(points=65),
            "p3": SimpleNamespace(points=10),
        }
    )
    assert margin_tanh_reward(three, "p1") == -math.tanh(1)
    assert win_margin_reward(three, "p1") == 0.5 * -1 + 0.5 * (-15 / MARGIN_SCALE)
