"""`quack_rl.rl.phase_entropy`: per-phase policy entropy of a model (#334).

The fast tests use small synthetic arrays only (no file under `data/`)."""

import math
import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

from quack_rl.engine import Phase
from quack_rl.rl.encode import vector_names
from quack_rl.rl.phase_entropy import (
    UNKNOWN,
    format_table,
    masked_stats,
    npz_rows,
    overall_entropy,
    phase_columns,
    phase_labels,
    phase_rows,
)
from quack_rl.rules import load_ruleset

REPO = Path(__file__).resolve().parents[1]
RS = load_ruleset("v2.3")


def test_one_legal_action_has_entropy_zero():
    logits = np.array([[3.0, -1.0, 0.5, 2.0]])
    mask = np.array([[False, True, False, False]])
    entropy, legal, top = masked_stats(logits, mask)
    assert entropy[0] == pytest.approx(0.0, abs=1e-12)
    assert legal[0] == 1
    assert top[0] == pytest.approx(1.0)


@pytest.mark.parametrize("k", [2, 3, 7])
def test_uniform_over_k_legal_actions_gives_log_k(k):
    logits = np.zeros((1, 10))
    logits[0, k:] = 5.0  # the illegal actions have a higher logit, but are masked out
    mask = np.zeros((1, 10), dtype=bool)
    mask[0, :k] = True
    entropy, legal, top = masked_stats(logits, mask)
    assert entropy[0] == pytest.approx(math.log(k))
    assert legal[0] == k
    assert top[0] == pytest.approx(1.0 / k)


def test_masked_out_actions_do_not_change_the_entropy():
    rng = np.random.default_rng(0)
    logits = rng.normal(size=(5, 12))
    mask = rng.random((5, 12)) < 0.5
    mask[:, 0] = True
    other = logits.copy()
    other[~mask] = rng.normal(scale=50.0, size=int((~mask).sum()))
    a = masked_stats(logits, mask)
    b = masked_stats(other, mask)
    for x, y in zip(a, b, strict=True):
        np.testing.assert_allclose(x, y)
    # the same as the entropy of the softmax over the legal entries alone
    row = logits[0][mask[0]]
    p = np.exp(row - row.max())
    p /= p.sum()
    assert a[0][0] == pytest.approx(float(-(p * np.log(p)).sum()))


def test_top_share_counts_decisions_above_099():
    logits = np.array([[10.0, 0.0], [1.0, 0.0]])
    mask = np.ones((2, 2), dtype=bool)
    _, _, top = masked_stats(logits, mask)
    assert top[0] > 0.99 > top[1]


def test_phase_labels_read_the_phase_flags():
    names = vector_names(RS)
    cols = phase_columns(names)
    assert [name for name, _ in cols] == [p.value for p in Phase]
    obs = np.zeros((4, len(names)), dtype=np.float32)
    shop = dict(cols)["shop"]
    brew = dict(cols)["brew"]
    obs[0, shop] = 1.0
    obs[1, brew] = 1.0
    obs[2, [shop, brew]] = 1.0  # two flags: unknown
    # row 3 has no flag: unknown
    assert list(phase_labels(obs, cols)) == ["shop", "brew", UNKNOWN, UNKNOWN]


def test_phase_rows_group_by_phase_and_leave_out_single_action_decisions():
    phases = np.array(["shop", "shop", "brew", UNKNOWN, "brew"])
    entropy = np.array([0.5, 1.5, 0.2, 0.3, 0.0])
    legal = np.array([2, 4, 3, 2, 1])  # the last one has one legal action: left out
    top = np.array([0.5, 0.3, 0.995, 0.8, 1.0])
    rows = {row["phase"]: row for row in phase_rows(phases, entropy, legal, top)}
    assert list(rows) == [*(p.value for p in Phase), UNKNOWN]
    assert rows["shop"]["count"] == 2
    assert rows["shop"]["entropy"] == pytest.approx(1.0)
    assert rows["shop"]["legal"] == pytest.approx(3.0)
    assert rows["shop"]["log_legal"] == pytest.approx((math.log(2) + math.log(4)) / 2)
    assert rows["shop"]["top99"] == pytest.approx(0.0)
    assert rows["brew"]["count"] == 1
    assert rows["brew"]["top99"] == pytest.approx(1.0)
    assert rows[UNKNOWN]["count"] == 1
    assert rows["ruby"]["count"] == 0
    assert rows["ruby"]["entropy"] is None


def test_format_table_shows_dash_for_a_phase_without_decisions():
    rows = phase_rows(np.array(["shop"]), np.array([0.7]), np.array([3]), np.array([0.6]))
    text = format_table(rows)
    lines = {line.split()[0]: line.split() for line in text.splitlines()[1:]}
    assert lines["shop"][1:] == ["1", "0.700", "3.00", "1.099", "0.000"]
    assert lines["ruby"][1:] == ["0", "-", "-", "-", "-"]
    assert lines[UNKNOWN][1] == "0"


def test_overall_entropy_counts_single_action_decisions_as_zero():
    entropy = np.array([0.0, 1.0, 2.0, 0.0])
    legal = np.array([1, 2, 3, 1])
    everything, multi = overall_entropy(entropy, legal)
    assert everything == pytest.approx(0.75)
    assert multi == pytest.approx(1.5)


def test_npz_rows_reads_an_uncompressed_npz_in_chunks(tmp_path):
    obs = np.arange(7 * 3, dtype=np.float32).reshape(7, 3)
    mask = (np.arange(7 * 2).reshape(7, 2) % 3 == 0).astype(np.int8)
    path = tmp_path / "d.npz"
    with path.open("wb") as handle:
        np.savez(handle, obs=obs, mask=mask, other=np.zeros(2))
    chunks = list(npz_rows(path, ("obs", "mask"), chunk=3))
    assert [len(c["obs"]) for c in chunks] == [3, 3, 1]
    np.testing.assert_array_equal(np.concatenate([c["obs"] for c in chunks]), obs)
    np.testing.assert_array_equal(np.concatenate([c["mask"] for c in chunks]), mask)
    limited = list(npz_rows(path, ("obs",), chunk=3, limit=4))
    np.testing.assert_array_equal(np.concatenate([c["obs"] for c in limited]), obs[:4])


def test_npz_rows_refuses_a_compressed_member(tmp_path):
    path = tmp_path / "c.npz"
    np.savez_compressed(path, obs=np.zeros((3, 2), dtype=np.float32))
    with pytest.raises(ValueError, match="compressed"):
        list(npz_rows(path, ("obs",)))


@pytest.mark.slow
def test_script_end_to_end_on_a_tiny_model(tmp_path, monkeypatch, capsys):
    """A tiny BC model and a tiny PPO checkpoint, a small synthetic dataset, one game per preset."""
    pytest.importorskip("sb3_contrib")
    import torch
    from sb3_contrib import MaskablePPO

    from quack_rl.rl.ppo_run import policy_kwargs
    from quack_rl.rl.single_env import QuackEnv

    env = QuackEnv(rules="v2.3")
    model = MaskablePPO("MlpPolicy", env, policy_kwargs=policy_kwargs(16), device="cpu", seed=0)
    zip_path = tmp_path / "step_1.zip"
    model.save(str(zip_path))
    n_obs = env.observation_space.shape[0]
    n_act = env.action_space.n
    bc = {
        "0.weight": torch.zeros(16, n_obs),
        "0.bias": torch.zeros(16),
        "2.weight": torch.zeros(16, 16),
        "2.bias": torch.zeros(16),
        "4.weight": torch.zeros(n_act, 16),
        "4.bias": torch.zeros(n_act),
    }
    bc_path = tmp_path / "model.pt"
    torch.save(bc, bc_path)

    names = vector_names(RS)
    cols = dict(phase_columns(names))
    obs = np.zeros((6, n_obs), dtype=np.float32)
    obs[:3, cols["shop"]] = 1.0
    obs[3:5, cols["brew"]] = 1.0
    mask = np.zeros((6, n_act), dtype=np.int8)
    mask[:, :3] = 1
    mask[5, 1:] = 0  # one legal action
    data = tmp_path / "dataset.npz"
    with data.open("wb") as handle:
        np.savez(handle, obs=obs, mask=mask)

    script = REPO / "scripts" / "phase_entropy.py"
    argv = [str(script), str(zip_path), str(bc_path), "--hidden", "16", "--dataset", str(data)]
    monkeypatch.setattr(sys, "argv", [*argv, "--games", "1"])
    runpy.run_path(str(script), run_name="__main__")
    out = capsys.readouterr().out
    assert out.count("source: dataset") == 2
    assert out.count("source: own games") == 2
    # the BC actor is all zero: uniform over the three legal actions
    bc_part = out.split(str(bc_path))[1]
    shop = next(line for line in bc_part.splitlines() if line.startswith("shop"))
    assert shop.split()[1:4] == ["3", f"{math.log(3):.3f}", "3.00"]
    assert "overall mean entropy" in out
