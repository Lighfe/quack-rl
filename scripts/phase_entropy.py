"""Per-phase policy entropy of saved models, on dataset states and on the model's own games.

Usage: uv run --group rl python scripts/phase_entropy.py MODEL [MODEL ...] \
    [--dataset PATH] [--dataset-limit N] [--games N] [--seed S] [--hidden H]

MODEL is a PPO checkpoint (`data/experiments/<id>/seed<k>/checkpoints/step_<n>.zip`), a saved
agent `data/agents/<name>/model.zip`, or a BC `model.pt` (`data/experiments/B2/seed<k>/model.pt`):
a BC file gives the step-0 actor, a fresh MaskablePPO with `--hidden` units whose actor is loaded
with `load_bc_into_actor`, as at the start of a PPO run with `init_from_bc`.

For each model one table per source of states, one row per phase (`Phase`, then `unknown`),
decisions with one legal action left out:

- dataset: the first `--dataset-limit` rows (default all) of `obs` and `mask` in `--dataset`,
  read in chunks
- own games: `--games` games against each preset bot (`PRESET_BOTS`), the model as a `PolicyBot`
  in `sampled` mode seeded with `--seed`, game i with chance seed `--seed` + i, seats alternating

Entropy in nats over the legal actions (as in MaskablePPO); `mean_logk` is the mean log of the
number of legal actions, the maximum for comparison; `top>0.99` is the share of decisions whose
top action has probability above 0.99. Nothing is written.
"""

import argparse
import time
from pathlib import Path

from quack_rl.bots.presets import PRESET_BOTS
from quack_rl.rl.encode import vector_names
from quack_rl.rl.phase_entropy import (
    dataset_stats,
    format_table,
    load_model,
    overall_entropy,
    own_game_stats,
    phase_columns,
    phase_rows,
)
from quack_rl.rules import load_ruleset

RULES = "v2.3"
DATASET = Path("data/datasets/rulebots/dataset.npz")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("models", nargs="+", type=Path, help="model files (.zip or BC .pt)")
    parser.add_argument("--dataset", type=Path, default=DATASET, help="dataset .npz")
    parser.add_argument("--dataset-limit", type=int, default=None, help="first N dataset rows")
    parser.add_argument("--games", type=int, default=100, help="games per preset bot")
    parser.add_argument("--seed", type=int, default=0, help="seed of the own games")
    parser.add_argument("--hidden", type=int, default=256, help="network width for a BC .pt")
    args = parser.parse_args()

    columns = phase_columns(vector_names(load_ruleset(RULES)))
    print(f"rules {RULES}; entropy in nats over the legal actions")
    for path in args.models:
        start = time.time()
        model = load_model(path, hidden=args.hidden, rules=RULES)
        kind = "BC step-0 actor" if path.suffix == ".pt" else "PPO"
        print(f"\n=== model: {path} ({kind}) ===")

        stats = dataset_stats(model, args.dataset, columns, limit=args.dataset_limit)
        phases, entropy, legal, top = stats.arrays()
        print(f"\n--- source: dataset {args.dataset} ({len(legal)} states) ---")
        print(format_table(phase_rows(phases, entropy, legal, top)))
        print(f"left out (one legal action): {int((legal < 2).sum())}")

        stats, results = own_game_stats(model, PRESET_BOTS, args.games, args.seed, columns, RULES)
        phases, entropy, legal, top = stats.arrays()
        total = args.games * len(PRESET_BOTS)
        print(
            f"\n--- source: own games, {args.games} per preset ({total} games), "
            f"seed {args.seed}, sampled ({len(legal)} decisions) ---"
        )
        print(format_table(phase_rows(phases, entropy, legal, top)))
        print(f"left out (one legal action): {int((legal < 2).sum())}")
        everything, multi = overall_entropy(entropy, legal)
        print(
            f"overall mean entropy: all decisions {everything:.3f} (n={len(legal)}); "
            f"two or more legal actions {multi:.3f} (n={int((legal >= 2).sum())})"
        )
        for spec, result in results.items():
            print(
                f"win rate vs {spec}: {result.win_rate:.3f} "
                f"({result.wins}W {result.draws}D {result.losses}L)"
            )
        print(f"time: {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
