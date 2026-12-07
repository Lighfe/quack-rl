"""Policy entropy of a saved model per game phase (#334).

`ppo.csv` logs one entropy per update, averaged over all decisions, and draw decisions dominate
that average. This module measures the entropy of the masked action distribution per phase, on
two sources of states: recorded states of a dataset `.npz` (`obs` and `mask`), and the model's own
games against the preset bots (`PolicyBot` in `sampled` mode).

The entropy is the one `MaskablePPO` uses: the softmax over the legal actions only, in nats. The
phase of a state is read from its `phase.*` entries (`vector_names`); a state with not exactly
one of them equal to 1 is `unknown`. The rows leave out decisions with one legal action.

numpy only at import; torch and SB3 are imported inside the functions that need them.
"""

import math
import zipfile
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from quack_rl.engine import Phase
from quack_rl.rl.policy_bot import PolicyBot

UNKNOWN = "unknown"
TOP = 0.99  # a decision is near-deterministic when its top action has probability above this
ROW_PHASES: tuple[str, ...] = (*(p.value for p in Phase), UNKNOWN)


def masked_stats(logits: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per row of `logits` (n, A) and the boolean `mask` (n, A): the entropy in nats of the
    softmax over the legal entries, the number of legal actions, and the top probability.

    Masked-out logits do not matter. A row without a legal action raises ValueError."""
    logits = np.asarray(logits, dtype=np.float64)
    mask = np.asarray(mask, dtype=bool)
    legal = mask.sum(axis=1)
    if (legal == 0).any():
        raise ValueError("a row has no legal action")
    z = np.where(mask, logits, -np.inf)
    z = z - z.max(axis=1, keepdims=True)
    log_p = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
    p = np.exp(log_p)
    entropy = -np.where(mask, p * np.where(mask, log_p, 0.0), 0.0).sum(axis=1)
    return np.maximum(entropy, 0.0), legal, p.max(axis=1)


def phase_columns(names: Sequence[str]) -> list[tuple[str, int]]:
    """(phase, index) of each `phase.*` entry of the observation vector names."""
    return [(n.removeprefix("phase."), i) for i, n in enumerate(names) if n.startswith("phase.")]


def phase_labels(obs: np.ndarray, columns: Sequence[tuple[str, int]]) -> np.ndarray:
    """The phase of each observation row: the one `phase.*` entry equal to 1, else `unknown`."""
    flags = np.asarray(obs)[:, [i for _, i in columns]] == 1.0
    names = np.array([p for p, _ in columns], dtype=object)
    one = flags.sum(axis=1) == 1
    labels = np.full(len(flags), UNKNOWN, dtype=object)
    labels[one] = names[flags[one].argmax(axis=1)]
    return labels


def phase_rows(
    phases: np.ndarray, entropy: np.ndarray, legal: np.ndarray, top: np.ndarray
) -> list[dict[str, Any]]:
    """One row per phase (`Phase` order, then `unknown`) over the decisions with two or more
    legal actions: count, mean entropy, mean number of legal actions, mean log of it, and the
    share of decisions whose top probability is above `TOP`. The means are None for count 0."""
    phases = np.asarray(phases, dtype=object)
    legal = np.asarray(legal)
    keep = legal >= 2
    rows = []
    for phase in ROW_PHASES:
        sel = keep & (phases == phase)
        n = int(sel.sum())
        row: dict[str, Any] = {"phase": phase, "count": n}
        if n:
            row["entropy"] = float(np.mean(np.asarray(entropy)[sel]))
            row["legal"] = float(np.mean(legal[sel]))
            row["log_legal"] = float(np.mean(np.log(legal[sel])))
            row["top99"] = float(np.mean(np.asarray(top)[sel] > TOP))
        else:
            row.update(entropy=None, legal=None, log_legal=None, top99=None)
        rows.append(row)
    return rows


def overall_entropy(entropy: np.ndarray, legal: np.ndarray) -> tuple[float, float]:
    """Mean entropy over all decisions (one legal action counts as 0), and over the decisions
    with two or more legal actions (nan when there is none)."""
    entropy = np.where(np.asarray(legal) >= 2, np.asarray(entropy, dtype=np.float64), 0.0)
    multi = np.asarray(legal) >= 2
    everything = float(entropy.mean()) if len(entropy) else math.nan
    return everything, float(entropy[multi].mean()) if multi.any() else math.nan


HEADER = ("phase", "decisions", "mean_H", "mean_legal", "mean_logk", "top>0.99")


def format_table(rows: Sequence[dict[str, Any]]) -> str:
    """The rows as a fixed-width table: entropy and log k with 3 decimals, `-` for no data."""

    def cell(value: float | None, digits: int) -> str:
        return "-" if value is None else f"{value:.{digits}f}"

    lines = [f"{HEADER[0]:<12}" + "".join(f"{h:>12}" for h in HEADER[1:])]
    for r in rows:
        cells = (
            str(r["count"]),
            cell(r["entropy"], 3),
            cell(r["legal"], 2),
            cell(r["log_legal"], 3),
            cell(r["top99"], 3),
        )
        lines.append(f"{r['phase']:<12}" + "".join(f"{c:>12}" for c in cells))
    return "\n".join(lines)


# --- dataset source ---------------------------------------------------------------------------


def _npz_member(path: Path, name: str) -> tuple[int, np.dtype, tuple[int, ...]]:
    """(byte offset of the array data, dtype, shape) of the member `<name>.npy` of an `.npz`.

    Raise ValueError when the member is compressed or Fortran ordered."""
    with zipfile.ZipFile(path) as zf:
        info = zf.getinfo(f"{name}.npy")
    if info.compress_type != zipfile.ZIP_STORED:
        raise ValueError(f"{path}: {name}.npy is compressed; only stored members can be read")
    with open(path, "rb") as handle:
        handle.seek(info.header_offset)
        local = handle.read(30)
        if local[:4] != b"PK\x03\x04":
            raise ValueError(f"{path}: no local file header for {name}.npy")
        name_len = int.from_bytes(local[26:28], "little")
        extra_len = int.from_bytes(local[28:30], "little")
        handle.seek(info.header_offset + 30 + name_len + extra_len)
        version = np.lib.format.read_magic(handle)
        if version == (1, 0):
            shape, fortran, dtype = np.lib.format.read_array_header_1_0(handle)
        else:
            shape, fortran, dtype = np.lib.format.read_array_header_2_0(handle)
        if fortran and len(shape) > 1:
            raise ValueError(f"{path}: {name}.npy is Fortran ordered")
        return handle.tell(), np.dtype(dtype), tuple(shape)


def npz_rows(
    path: Path | str, names: Sequence[str], chunk: int = 8192, limit: int | None = None
) -> Iterator[dict[str, np.ndarray]]:
    """Yield chunks of the first `limit` rows (all rows for None) of the named arrays of an
    uncompressed `.npz`, each read from the file at its offset, so no array is loaded whole."""
    path = Path(path)
    members = {n: _npz_member(path, n) for n in names}
    rows = {shape[0] for _, _, shape in members.values()}
    if len(rows) != 1:
        raise ValueError(f"{path}: the arrays {list(names)} differ in their number of rows")
    total = rows.pop()
    if limit is not None:
        total = min(total, limit)
    with open(path, "rb") as handle:
        for start in range(0, total, chunk):
            stop = min(start + chunk, total)
            out = {}
            for n, (offset, dtype, shape) in members.items():
                width = int(np.prod(shape[1:], dtype=np.int64))
                handle.seek(offset + start * width * dtype.itemsize)
                data = np.fromfile(handle, dtype=dtype, count=(stop - start) * width)
                out[n] = data.reshape((stop - start, *shape[1:]))
            yield out


# --- models -----------------------------------------------------------------------------------


def load_model(path: Path | str, hidden: int = 256, rules: str = "v2.3") -> Any:
    """A MaskablePPO model: `MaskablePPO.load` for a `.zip`; for a BC `model.pt` a fresh model
    with `policy_kwargs(hidden)` whose actor gets the BC weights (`load_bc_into_actor`), as at the
    start of a PPO run with `init_from_bc`."""
    from sb3_contrib import MaskablePPO

    path = Path(path)
    if path.suffix == ".zip":
        return MaskablePPO.load(str(path), device="cpu")
    if path.suffix == ".pt":
        import torch

        from quack_rl.rl.ppo_run import load_bc_into_actor, policy_kwargs
        from quack_rl.rl.single_env import QuackEnv

        model = MaskablePPO(
            "MlpPolicy",
            QuackEnv(rules=rules),
            policy_kwargs=policy_kwargs(hidden),
            device="cpu",
            seed=0,
        )
        load_bc_into_actor(model, torch.load(path, map_location="cpu", weights_only=True))
        return model
    raise ValueError(f"{path}: expected a .zip (PPO) or a .pt (BC) model file")


def model_logits(model: Any, obs: np.ndarray) -> np.ndarray:
    """The actor's action log-probabilities (unmasked) for a batch of observations."""
    import torch

    policy = model.policy
    obs_tensor, _ = policy.obs_to_tensor(np.asarray(obs, dtype=np.float32))
    with torch.no_grad():
        dist = policy.get_distribution(obs_tensor)
    return dist.distribution.logits.cpu().numpy()


class Stats:
    """Collected decisions: phase, entropy, number of legal actions, top probability."""

    def __init__(self) -> None:
        self.parts: list[tuple[np.ndarray, ...]] = []

    def add(self, phases, entropy, legal, top) -> None:
        self.parts.append((np.asarray(phases, dtype=object), entropy, legal, top))

    def arrays(self) -> tuple[np.ndarray, ...]:
        if not self.parts:
            empty = np.zeros(0)
            return np.zeros(0, dtype=object), empty, empty.astype(int), empty
        return tuple(np.concatenate(cols) for cols in zip(*self.parts, strict=True))


def dataset_stats(
    model: Any,
    path: Path | str,
    columns: Sequence[tuple[str, int]],
    limit: int | None = None,
    chunk: int = 8192,
) -> Stats:
    """The decisions of the recorded states of a dataset `.npz` (its `obs` and `mask`)."""
    stats = Stats()
    for part in npz_rows(path, ("obs", "mask"), chunk=chunk, limit=limit):
        mask = part["mask"].astype(bool)
        entropy, legal, top = masked_stats(model_logits(model, part["obs"]), mask)
        stats.add(phase_labels(part["obs"], columns), entropy, legal, top)
    return stats


class RecordingPolicyBot(PolicyBot):
    """A `PolicyBot` in `sampled` mode that records each decision's phase and masked stats."""

    def __init__(self, model: Any, columns, stats: Stats, rules: str = "v2.3", seed: int = 0):
        super().__init__(model, rules=rules, mode="sampled", seed=seed)
        self._columns = columns
        self.stats = stats

    def _probs(self, obs: Any, mask: np.ndarray) -> np.ndarray:
        probs = super()._probs(obs, mask)
        obs = np.asarray(obs, dtype=np.float32)[None, :]
        entropy, legal, top = masked_stats(model_logits(self.model, obs), mask[None, :])
        self.stats.add(phase_labels(obs, self._columns), entropy, legal, top)
        return probs


def own_game_stats(
    model: Any,
    opponents: Sequence[str],
    games: int,
    seed: int,
    columns: Sequence[tuple[str, int]],
    rules: str = "v2.3",
) -> tuple[Stats, dict[str, Any]]:
    """The decisions of `games` games against each opponent (`evaluate`: chance seed
    `seed + i`, seat alternating), the model as a sampled `PolicyBot` seeded with `seed`.
    Also returns the eval result per opponent."""
    from quack_rl.rl.evaluate import evaluate

    stats = Stats()
    results = {}
    for spec in opponents:
        bot = RecordingPolicyBot(model, columns, stats, rules=rules, seed=seed)
        results[spec] = evaluate(bot, spec, games=games, seed=seed, rules=rules)
    return stats, results
