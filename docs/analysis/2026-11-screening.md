# Screening (November 2026)

Stage: #309. Spec: `docs/specs/2026-11-09-screening-and-bc-start.md` ("Choice rules", "The
screening record"). Part 1 is the screening of S0, S1 and S2 and the choice of X. Part 2 (S3-S5
and the long run) is #314. The full report is #298. Part 3 (#318) states the shortcomings of
the stage.

The run folders are in `data/experiments/` (git-ignored, not committed); the rows below are
copied from them.

## Part 1: Screening 1 (S0, S1, S2)

Issue: #313. Configs: `experiments/S0.json`, `experiments/S1.json`, `experiments/S2.json` (3 seeds, `steps` 962,560, `checkpoint_every` 96,256, so 10 checkpoints). The runs went one after another on the laptop (8 cores, CPU, 15 GB RAM).

### Commands

S0:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S0.json --out data/experiments --threads 1
```

S1:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S1.json --out data/experiments --threads 1
```

S2:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S2.json --out data/experiments --threads 1
```

S1 again, with `--resume` (see "Run data"):

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S1.json --out data/experiments --threads 1 --resume
```

### Run data

Wall time, exit status and `Maximum resident set size` are from `/usr/bin/time -v`; start and end are UTC.

| experiment | start | end | wall time | exit status | Maximum resident set size (kB) | `--resume` |
|---|---|---|---|---|---|---|
| S0 | 2026-11-09T18:47:00Z | 2026-11-09T20:59:08Z | 2:12:08 | 0 | 827,204 | no |
| S1 | 2026-11-10T08:00:53Z | 2026-11-10T10:05:48Z | 2:04:54 | 0 | 824,580 | yes |
| S2 | 2026-11-10T10:05:48Z | 2026-11-10T12:11:05Z | 2:05:17 | 0 | 830,380 | no |

S1 first started at 2026-11-09T20:59:08Z. The laptop shut down before its first checkpoint; the seed folders had `config.json` and `ppo.csv` and no checkpoint. The same command with `--resume` (`experiments/README.md`, "Resume after an interruption") restarted each seed from step 0 with the same config, seed and budget, and dropped the `ppo.csv` rows of the first start. The S1 row above is the resumed command.

Planned time per experiment (`experiments/README.md`, "Step budget"): 962,560 / 194.2 + 328 = 5,284.5 s (1:28:05).

Per seed (`done.json` and `config.json`):

| experiment | seed | `steps` in `done.json` | `train_seconds` | `git_commit` |
|---|---|---|---|---|
| S0 | 0 | 962,560 | 7374.8 | `6cebada` |
| S0 | 1 | 962,560 | 7424.2 | `6cebada` |
| S0 | 2 | 962,560 | 7431.7 | `6cebada` |
| S1 | 0 | 962,560 | 7159.2 | `6cebada` |
| S1 | 1 | 962,560 | 7169.3 | `6cebada` |
| S1 | 2 | 962,560 | 7162.8 | `6cebada` |
| S2 | 0 | 962,560 | 7201.7 | `6cebada` |
| S2 | 1 | 962,560 | 7161.6 | `6cebada` |
| S2 | 2 | 962,560 | 7167.2 | `6cebada` |

sha256 of the `final_eval.csv` files:

| file | sha256 |
|---|---|
| `data/experiments/S0/seed0/final_eval.csv` | `e8f758f8a1575dac90a120e09379dc0cbc88edca2b4447872f47e219060f1401` |
| `data/experiments/S0/seed1/final_eval.csv` | `99563717d0120cadbec91dfc6a0d7746067689d694aaf4402435a8ff27b71ae2` |
| `data/experiments/S0/seed2/final_eval.csv` | `56b65d66366536171c4aafc931dab277c19232ecf29eb3f722728a2a9650460d` |
| `data/experiments/S1/seed0/final_eval.csv` | `6856761739d3f70e791a72dc04aa6ac54dc6bf92cb62b99110e29e6aa643d8fb` |
| `data/experiments/S1/seed1/final_eval.csv` | `31ff73fb1fa9b74aea25183a986e6e4abfccd3351bf2e018dbcc8f9e05eb950a` |
| `data/experiments/S1/seed2/final_eval.csv` | `5178fc53fd032d9716a15f1258a6a1f5012a158e0500d8b9e358be4ccbeec6c0` |
| `data/experiments/S2/seed0/final_eval.csv` | `4de2329554f58628609829fb318b1a452c0ae3cc1a718814d70a29c987f7d82c` |
| `data/experiments/S2/seed1/final_eval.csv` | `ca608d27dab61809040d29ddaa4777e2583529e608c697119c8d689eb70f030b` |
| `data/experiments/S2/seed2/final_eval.csv` | `9262a6b55586e01cbf2f2d459408a8ba8ebb160349a9a624b059d087e5125219` |

### Final tables

All rows of the three `final_eval.csv` files of each experiment, copied unchanged (`seed` added from the folder name). The score uses only the `greedy` rows against the three presets; the `bot:random` rows and the `sampled` rows are reported, not scored.

#### S0

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 1 | 199 | 0.0025 | 0.0002610559935489268 | 0.023490043751831318 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 1 | 198 | 0.0075 | 0.0017339693431557834 | 0.03182867713845179 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:random | greedy | 200 | 183 | 5 | 12 | 0.9275 | 0.8829451897693888 | 0.9559420561780482 |
| 0 | 962560 | bot:random | sampled | 200 | 182 | 3 | 15 | 0.9175 | 0.8710525784724623 | 0.9482115740025201 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:random | greedy | 200 | 183 | 3 | 14 | 0.9225 | 0.8769783116480144 | 0.9520973875631952 |
| 1 | 962560 | bot:random | sampled | 200 | 175 | 6 | 19 | 0.89 | 0.839073090026985 | 0.926227555398747 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 1 | 2 | 197 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 2 | 0 | 198 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:random | greedy | 200 | 193 | 5 | 2 | 0.9775 | 0.9462425386479816 | 0.9907601746617289 |
| 2 | 962560 | bot:random | sampled | 200 | 190 | 5 | 5 | 0.9625 | 0.9262855544509103 | 0.9812825186501182 |

#### S1

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:random | greedy | 200 | 187 | 8 | 5 | 0.955 | 0.9167032959981803 | 0.976147456998507 |
| 0 | 962560 | bot:random | sampled | 200 | 173 | 12 | 15 | 0.895 | 0.8448196800887696 | 0.9302925120731899 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 2 | 0 | 198 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:random | greedy | 200 | 137 | 20 | 43 | 0.735 | 0.6698242380737758 | 0.7913184585289088 |
| 1 | 962560 | bot:random | sampled | 200 | 133 | 18 | 49 | 0.71 | 0.6436252189922268 | 0.7684597439293211 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:random | greedy | 200 | 114 | 18 | 68 | 0.615 | 0.5459986722024608 | 0.6796669027307678 |
| 2 | 962560 | bot:random | sampled | 200 | 119 | 20 | 61 | 0.645 | 0.5765211307549043 | 0.7080137245956883 |

#### S2

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:random | greedy | 200 | 195 | 3 | 2 | 0.9825 | 0.9532402731826399 | 0.9935739868632978 |
| 0 | 962560 | bot:random | sampled | 200 | 190 | 1 | 9 | 0.9525 | 0.913552896371098 | 0.9743920832574756 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 14 | 1 | 185 | 0.0725 | 0.044057943821951794 | 0.11705481023061112 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 6 | 3 | 191 | 0.0375 | 0.01871748134988186 | 0.07371444554908971 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 6 | 3 | 191 | 0.0375 | 0.01871748134988186 | 0.07371444554908971 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 3 | 1 | 196 | 0.0175 | 0.00642601313670221 | 0.04675972681736004 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 6 | 3 | 191 | 0.0375 | 0.01871748134988186 | 0.07371444554908971 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 6 | 2 | 192 | 0.035 | 0.017055542008567192 | 0.07047061152229073 |
| 1 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 962560 | bot:random | sampled | 200 | 199 | 0 | 1 | 0.995 | 0.9722262956021069 | 0.9991168312843989 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 2 | 0 | 198 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:random | greedy | 200 | 193 | 2 | 5 | 0.97 | 0.9361057075454807 | 0.9861796856598887 |
| 2 | 962560 | bot:random | sampled | 200 | 193 | 2 | 5 | 0.97 | 0.9361057075454807 | 0.9861796856598887 |

### Scores

Score = mean of `win_rate` over the 9 `greedy` rows against `bot:topchip-draw20-pts6`, `bot:spendmost-draw20-pts6` and `bot:blackpurple-draw20-pts6` (3 seeds x 3 presets).

| experiment | score |
|---|---|
| S0 | 0.0036 |
| S1 | 0.0011 |
| S2 | 0.0181 |

The snippet that computed the scores and X (run from the repo root):

```python
import csv
from pathlib import Path

PRESETS = ("bot:topchip-draw20-pts6", "bot:spendmost-draw20-pts6", "bot:blackpurple-draw20-pts6")


def score(exp: str, root: Path = Path("data/experiments")) -> float:
    """Mean greedy final win rate against the three presets over seeds 0, 1, 2 (9 rows)."""
    rates = []
    for seed in (0, 1, 2):
        with open(root / exp / f"seed{seed}" / "final_eval.csv", newline="") as f:
            for row in csv.DictReader(f):
                if row["mode"] == "greedy" and row["opponent"] in PRESETS:
                    rates.append(float(row["win_rate"]))
    assert len(rates) == 9
    return sum(rates) / len(rates)


scores = {exp: score(exp) for exp in ("S0", "S1", "S2")}
M = max(scores.values())
X = next(exp for exp in ("S0", "S1", "S2") if scores[exp] >= M - 0.01)
```

### Learning curves

Per checkpoint `step` of `eval.csv`: the mean of `win_rate` over the 9 `greedy` rows against the three presets (3 seeds x 3 presets, 50 games each).

| step | S0 | S1 | S2 |
|---|---|---|---|
| 96,256 | 0.0078 | 0.0167 | 0.0222 |
| 192,512 | 0.0022 | 0.0100 | 0.0056 |
| 288,768 | 0.0122 | 0.0244 | 0.0222 |
| 385,024 | 0.0244 | 0.0022 | 0.0400 |
| 481,280 | 0.0000 | 0.0133 | 0.0022 |
| 577,536 | 0.0000 | 0.0000 | 0.0144 |
| 673,792 | 0.0067 | 0.0000 | 0.0167 |
| 770,048 | 0.0111 | 0.0056 | 0.0011 |
| 866,304 | 0.0000 | 0.0078 | 0.0156 |
| 962,560 | 0.0000 | 0.0000 | 0.0133 |

### Choice of X

Rule (spec `docs/specs/2026-11-09-screening-and-bc-start.md`, "Choice rules"): M = the highest score; X = the first of S0, S1, S2 whose score is >= M - 0.01 (unrounded scores, the bound counts as within).

```
M        = max(0.0036, 0.0011, 0.0181) = 0.0181
M - 0.01 = 0.0081
S0: 0.0036 < 0.0081  not within
S1: 0.0011 < 0.0081  not within
S2: 0.0181 >= 0.0081  within
```

Unrounded: S0 = 0.0036111111111111114, S1 = 0.0011111111111111111, S2 = 0.018055555555555557, M - 0.01 = 0.008055555555555557.

X: S2

## Part 2: Screening 2 (S3, S4, S5)

Issue: #314. Configs: `experiments/S3.json` (S2 with `init_from_bc` = `data/experiments/B0/seed{seed}/model.pt` and `critic_warmup_steps` 51,200), `experiments/S4.json` and `experiments/S5.json` (S3 with `B1`, `B2` in the path). 3 seeds, `steps` 962,560, `checkpoint_every` 96,256, so 10 checkpoints. PPO seed k starts from the BC model of seed k (paired seeds, #311). The runs went one after another on the laptop (8 cores, CPU, 15 GB RAM).

### Commands

S3:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S3.json --out data/experiments --threads 1
```

S4:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S4.json --out data/experiments --threads 1
```

S5:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S5.json --out data/experiments --threads 1
```

### Run data

Wall time, exit status and `Maximum resident set size` are from `/usr/bin/time -v`; start and end are UTC.

| experiment | start | end | wall time | exit status | Maximum resident set size (kB) | `--resume` |
|---|---|---|---|---|---|---|
| S3 | 2026-11-10T12:50:02Z | 2026-11-10T14:52:57Z | 2:02:54 | 0 | 827,776 | no |
| S4 | 2026-11-10T14:52:57Z | 2026-11-10T16:50:24Z | 1:57:26 | 0 | 832,956 | no |
| S5 | 2026-11-10T16:50:24Z | 2026-11-10T18:47:20Z | 1:56:56 | 0 | 833,608 | no |

Planned time per experiment (`experiments/README.md`, "Step budget"): 962,560 / 194.2 + 328 = 5,284.5 s (1:28:05).

Per seed (`done.json` and `config.json`):

| experiment | seed | `steps` in `done.json` | `train_seconds` | `git_commit` |
|---|---|---|---|---|
| S3 | 0 | 962,560 | 6986.2 | `fc4b843` |
| S3 | 1 | 962,560 | 6968.5 | `fc4b843` |
| S3 | 2 | 962,560 | 6958.6 | `fc4b843` |
| S4 | 0 | 962,560 | 6614.6 | `fc4b843` |
| S4 | 1 | 962,560 | 6657.1 | `fc4b843` |
| S4 | 2 | 962,560 | 6654.1 | `fc4b843` |
| S5 | 0 | 962,560 | 6647.6 | `fc4b843` |
| S5 | 1 | 962,560 | 6685.3 | `fc4b843` |
| S5 | 2 | 962,560 | 6648.8 | `fc4b843` |

BC start per seed (`init_from_bc_path` and `init_from_bc_sha256` in each `config.json`):

| experiment | seed | `init_from_bc_path` | `init_from_bc_sha256` |
|---|---|---|---|
| S3 | 0 | `data/experiments/B0/seed0/model.pt` | `20ed0110b1c07d5d8846806bb77d0f4edb0cc3d9e2e8c4d86e91b4a9602f2292` |
| S3 | 1 | `data/experiments/B0/seed1/model.pt` | `2ee87043528abcf1a546599da3db47e658c0c288c87c8a0af3303888ab005c59` |
| S3 | 2 | `data/experiments/B0/seed2/model.pt` | `a30f1d8d0e5ce3d926feb0b9b025108d26ab64ec54715fdfb4296eced2805d8c` |
| S4 | 0 | `data/experiments/B1/seed0/model.pt` | `9406c52f8ee6271d5edbca49cae44dc7a4a66684e3aec9a5cf8520466ed325a0` |
| S4 | 1 | `data/experiments/B1/seed1/model.pt` | `0b59a1040777e3026d538132ec2626053162dec057ebd2d9a9147fcfc75752ab` |
| S4 | 2 | `data/experiments/B1/seed2/model.pt` | `46133eeb5e39db7c087a4b651866ce66b7ca65f2205a2c1b1b060ceb68ae3a11` |
| S5 | 0 | `data/experiments/B2/seed0/model.pt` | `8b7b38923f1f7081c885916e346f13285bee54e577945a9fae216e37ada7bdc1` |
| S5 | 1 | `data/experiments/B2/seed1/model.pt` | `6503bd457bc4823c6df0da99e7f2a5be4659bb2b1f3829e15ddc41ce54645a1b` |
| S5 | 2 | `data/experiments/B2/seed2/model.pt` | `66e0f331d9ef0af1f83c1c20103285cbb1cc28ce703cc4255020ff6daacd7c70` |

sha256 of the `final_eval.csv` files:

| file | sha256 |
|---|---|
| `data/experiments/S3/seed0/final_eval.csv` | `1fe5587e4bbe6971340dba219fb35498134c26d0f0e8544cc97b742b37bf40c8` |
| `data/experiments/S3/seed1/final_eval.csv` | `775baed31f919cedff81076f9d66272b42332472d4f0a45d83cec40e34bdb057` |
| `data/experiments/S3/seed2/final_eval.csv` | `e693d2e4a9539626d6c9a523dc281e7c3a4ce02819010dd8eb84857ff508bba6` |
| `data/experiments/S4/seed0/final_eval.csv` | `b2e98309fcdaadd3d484da1be6ed54c5f851aa02bdc5da30d9096c295f979a6e` |
| `data/experiments/S4/seed1/final_eval.csv` | `89705bf4503456a65f4371cd58b12b9a79260c1ea16e2dd5a2c503f973a42c02` |
| `data/experiments/S4/seed2/final_eval.csv` | `c4992a3fe5399a72f8419fc6821b88542b0d664b0621f0fc713a351b1a80094e` |
| `data/experiments/S5/seed0/final_eval.csv` | `81f3cd3aedde1d7aaee78e6351208ad333dd320ffe1b3518805ece4947282091` |
| `data/experiments/S5/seed1/final_eval.csv` | `356c3f98ac03741a1726802d7424afaf8f934918dceed222a33186a3fa528b8d` |
| `data/experiments/S5/seed2/final_eval.csv` | `91765cf359490f9f3002495b617fbbba895e9777820a802c1f557221863b066b` |

### Final tables

All rows of the three `final_eval.csv` files of each experiment, copied unchanged (`seed` added from the folder name). The score uses only the `greedy` rows against the three presets; the `bot:random` rows and the `sampled` rows are reported, not scored.

#### S3

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 7 | 2 | 191 | 0.04 | 0.020405632066152306 | 0.07693206820093293 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 5 | 2 | 193 | 0.03 | 0.013820314340111346 | 0.06389429245451925 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 7 | 0 | 193 | 0.035 | 0.017055542008567192 | 0.07047061152229073 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 3 | 2 | 195 | 0.02 | 0.0078044264163494685 | 0.050287086905826436 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 4 | 3 | 193 | 0.0275 | 0.012253157236672575 | 0.06055567618984434 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 3 | 0 | 197 | 0.015 | 0.00511423779325831 | 0.04316572879269026 |
| 0 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 0 | 962560 | bot:random | sampled | 200 | 199 | 0 | 1 | 0.995 | 0.9722262956021069 | 0.9991168312843989 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 5 | 0 | 195 | 0.025 | 0.010724719651761264 | 0.05717834040664198 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 6 | 4 | 190 | 0.04 | 0.020405632066152306 | 0.07693206820093293 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 6 | 1 | 193 | 0.0325 | 0.01542221641510996 | 0.06719816374763429 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 2 | 197 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 6 | 2 | 192 | 0.035 | 0.017055542008567192 | 0.07047061152229073 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 2 | 0 | 198 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 1 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 962560 | bot:random | sampled | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 1 | 2 | 197 | 0.01 | 0.0027466581335444384 | 0.0357217617161768 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:random | greedy | 200 | 199 | 0 | 1 | 0.995 | 0.9722262956021069 | 0.9991168312843989 |
| 2 | 962560 | bot:random | sampled | 200 | 197 | 1 | 2 | 0.9875 | 0.9605077147773395 | 0.9961180920048256 |

#### S4

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 2 | 1 | 197 | 0.0125 | 0.003881907995174353 | 0.03949228522266056 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 1 | 199 | 0.0025 | 0.0002610559935489268 | 0.023490043751831318 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 1 | 199 | 0.0025 | 0.0002610559935489268 | 0.023490043751831318 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:random | greedy | 200 | 198 | 0 | 2 | 0.99 | 0.9642782382838231 | 0.9972533418664555 |
| 0 | 962560 | bot:random | sampled | 200 | 194 | 2 | 4 | 0.975 | 0.942821659593358 | 0.9892752803482386 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 24 | 4 | 172 | 0.13 | 0.0902820227966932 | 0.18366351872248407 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 10 | 2 | 188 | 0.055 | 0.03098534170345884 | 0.0957869987723084 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 12 | 4 | 184 | 0.07 | 0.042152171828342806 | 0.11405480885610647 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 3 | 1 | 196 | 0.0175 | 0.00642601313670221 | 0.04675972681736004 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 13 | 0 | 187 | 0.065 | 0.03837635464915299 | 0.10801907929906895 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 1 | 1 | 198 | 0.0075 | 0.0017339693431557834 | 0.03182867713845179 |
| 1 | 962560 | bot:random | greedy | 200 | 185 | 2 | 13 | 0.93 | 0.8859451911438936 | 0.9578478281716571 |
| 1 | 962560 | bot:random | sampled | 200 | 175 | 5 | 20 | 0.8875 | 0.836209761663897 | 0.9241851103937213 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:random | greedy | 200 | 198 | 2 | 0 | 0.995 | 0.9722262956021069 | 0.9991168312843989 |
| 2 | 962560 | bot:random | sampled | 200 | 199 | 0 | 1 | 0.995 | 0.9722262956021069 | 0.9991168312843989 |

#### S5

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 21 | 3 | 176 | 0.1125 | 0.07581488960627872 | 0.16379023833610287 |
| 0 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 11 | 3 | 186 | 0.0625 | 0.036507488557236185 | 0.10498217202287208 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 15 | 2 | 183 | 0.08 | 0.049840585889759974 | 0.12598948826714396 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 7 | 1 | 192 | 0.0375 | 0.01871748134988186 | 0.07371444554908971 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 10 | 0 | 190 | 0.05 | 0.02738264560076393 | 0.08957814813877599 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 10 | 2 | 188 | 0.055 | 0.03098534170345884 | 0.0957869987723084 |
| 0 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 0 | 962560 | bot:random | sampled | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 16 | 2 | 182 | 0.085 | 0.05374575017747561 | 0.13189587071565567 |
| 1 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 6 | 2 | 192 | 0.035 | 0.017055542008567192 | 0.07047061152229073 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 13 | 0 | 187 | 0.065 | 0.03837635464915299 | 0.10801907929906895 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 11 | 2 | 187 | 0.06 | 0.03465219425433187 | 0.1019316929576627 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 12 | 5 | 183 | 0.0725 | 0.044057943821951794 | 0.11705481023061112 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 13 | 9 | 178 | 0.0875 | 0.055712202024730345 | 0.13483519223651458 |
| 1 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 962560 | bot:random | sampled | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:topchip-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | sampled | 200 | 1 | 1 | 198 | 0.0075 | 0.0017339693431557834 | 0.03182867713845179 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | sampled | 200 | 1 | 0 | 199 | 0.005 | 0.0008831687156009814 | 0.02777370439789293 |
| 2 | 962560 | bot:random | greedy | 200 | 175 | 8 | 17 | 0.895 | 0.8448196800887696 | 0.9302925120731899 |
| 2 | 962560 | bot:random | sampled | 200 | 170 | 6 | 24 | 0.865 | 0.8107086162924745 | 0.9055342954521209 |

### Scores

Score = mean of `win_rate` over the 9 `greedy` rows against `bot:topchip-draw20-pts6`, `bot:spendmost-draw20-pts6` and `bot:blackpurple-draw20-pts6` (3 seeds x 3 presets). S2 is the reference row from part 1.

| experiment | score |
|---|---|
| S2 (reference, part 1) | 0.0181 |
| S3 | 0.0239 |
| S4 | 0.0314 |
| S5 | 0.0517 |

The snippet that computed the scores, the best BC arm and L (run from the repo root):

```python
import csv
from pathlib import Path

PRESETS = ("bot:topchip-draw20-pts6", "bot:spendmost-draw20-pts6", "bot:blackpurple-draw20-pts6")
X_SCORE = 0.018055555555555557  # S2, part 1


def score(exp: str, root: Path = Path("data/experiments")) -> float:
    """Mean greedy final win rate against the three presets over seeds 0, 1, 2 (9 rows)."""
    rates = []
    for seed in (0, 1, 2):
        with open(root / exp / f"seed{seed}" / "final_eval.csv", newline="") as f:
            for row in csv.DictReader(f):
                if row["mode"] == "greedy" and row["opponent"] in PRESETS:
                    rates.append(float(row["win_rate"]))
    assert len(rates) == 9
    return sum(rates) / len(rates)


scores = {exp: score(exp) for exp in ("S3", "S4", "S5")}
M = max(scores.values())
best = next(exp for exp in ("S3", "S5", "S4") if scores[exp] >= M - 0.01)
L = best if scores[best] - X_SCORE > 0.01 else "S2"
```

### Learning curves

Per checkpoint `step` of `eval.csv`: the mean of `win_rate` over the 9 `greedy` rows against the three presets (3 seeds x 3 presets, 50 games each). S2 is the reference column from part 1.

| step | S2 | S3 | S4 | S5 |
|---|---|---|---|---|
| 96,256 | 0.0222 | 0.1933 | 0.2933 | 0.2578 |
| 192,512 | 0.0056 | 0.0889 | 0.1967 | 0.1511 |
| 288,768 | 0.0222 | 0.0189 | 0.0900 | 0.0444 |
| 385,024 | 0.0400 | 0.0411 | 0.0422 | 0.1211 |
| 481,280 | 0.0022 | 0.0233 | 0.0189 | 0.1011 |
| 577,536 | 0.0144 | 0.0311 | 0.0200 | 0.0344 |
| 673,792 | 0.0167 | 0.0822 | 0.0111 | 0.0111 |
| 770,048 | 0.0011 | 0.0200 | 0.0256 | 0.0078 |
| 866,304 | 0.0156 | 0.0211 | 0.0133 | 0.0400 |
| 962,560 | 0.0133 | 0.0178 | 0.0189 | 0.0444 |

### Choice of the best BC arm

Rule (spec `docs/specs/2026-11-09-screening-and-bc-start.md`, "Choice rules"): M = the highest score of S3, S4, S5; the arm = the first of S3, S5, S4 whose score is >= M - 0.01 (unrounded scores, the bound counts as within).

```
M        = max(0.0239, 0.0314, 0.0517) = 0.0517
M - 0.01 = 0.0417
S3: 0.0239 < 0.0417  not within
S5: 0.0517 >= 0.0417  within
S4: 0.0314 < 0.0417  not within
```

Unrounded: S3 = 0.02388888888888889, S4 = 0.03138888888888889, S5 = 0.051666666666666666, M - 0.01 = 0.041666666666666664.

Best BC arm: S5

### Choice of the long run

Rule: the best BC arm if its score minus X's score is > 0.01 (strictly), otherwise S2 (X from scratch). X = S2 with the unrounded score 0.018055555555555557 (part 1).

```
S5 - S2 = 0.0517 - 0.0181 = 0.0336
0.0336 > 0.01
```

Unrounded: 0.051666666666666666 - 0.018055555555555557 = 0.033611111111111105.

L: S5

## Part 3: Shortcomings of stage #309

Issue: #318. Spec: `docs/specs/2026-11-11-ppo-update-size.md` ("Part 3 of the record"). This part
was written after the stage, before any new run. The numbers come from parts 1 and 2 and from the
`ppo.csv` files of the run folders.

### What went wrong

- **After S0-S2, every score was at the floor:** S0 0.0036, S1 0.0011, S2 0.0181, with 1,800
  scored greedy games each. S1 also beat `bot:random` less often than S0, although S1 trained
  against it: greedy final win rate, seeds 0, 1, 2, S1 0.955, 0.735, 0.615 against S0 0.9275,
  0.9225, 0.9775. The stage went on to screening 2 instead of asking why.
- **After S3-S5, every BC arm dropped on the learning curve** from its first checkpoint (S3
  0.1933, S4 0.2933, S5 0.2578 at step 96,256) to its last checkpoint (S3 0.0178, S4 0.0189, S5
  0.0444 at step 962,560). The final scores (S3 0.0239, S4 0.0314, S5 0.0517) stayed near the
  floor. The fixed rules still chose S5 and wrote L.
- **The stage review of #309 saw the drop** and still offered "run L = S5" as an option
  (https://github.com/Lighfe/quack-rl/issues/309#issuecomment-6776798379).
- **The training logs (`ppo.csv`) were never read.** The table below shows what they held.
- **The owner's part:** the owner did not watch the runs in the monitor.
- **What changes:** the PPO settings become config fields (#319), and every screening gets a
  sense check (`experiments/README.md`, "Sense check after a screening").

### PPO metrics

Per experiment and window: the mean over seeds 0, 1, 2 of the mean over the window's rows of
`data/experiments/<exp>/seed<k>/ppo.csv` (940 rows each, one row per update of 1,024 steps).
Windows, as 1-based data rows: first = rows 1-50, middle = rows 446-495, last = rows 891-940.

| experiment | window | `approx_kl` | `clip_fraction` | `entropy` | `explained_variance` | `mean_reward` |
|---|---|---|---|---|---|---|
| S0 | first | 0.0572 | 0.2328 | 0.4614 | 0.6754 | -0.9993 |
| S0 | middle | 0.1447 | 0.1526 | 0.1544 | 0.9557 | -0.9915 |
| S0 | last | 0.1213 | 0.1517 | 0.1707 | 0.9564 | -0.9964 |
| S1 | first | 0.0548 | 0.2458 | 0.5384 | 0.7029 | -0.7614 |
| S1 | middle | 0.1094 | 0.2166 | 0.2925 | 0.8839 | -0.7435 |
| S1 | last | 0.1133 | 0.1999 | 0.2583 | 0.8669 | -0.7674 |
| S2 | first | 0.0558 | 0.2446 | 0.5052 | 0.4201 | -0.5983 |
| S2 | middle | 0.1166 | 0.1923 | 0.2325 | 0.7332 | -0.5380 |
| S2 | last | 0.1327 | 0.1593 | 0.1764 | 0.7383 | -0.4952 |
| S3 | first | 0.0000 | 0.0000 | 0.1628 | 0.4792 | -0.0737 |
| S3 | middle | 0.1025 | 0.1700 | 0.2049 | 0.7456 | -0.5219 |
| S3 | last | 0.1252 | 0.1525 | 0.1619 | 0.7232 | -0.4852 |
| S4 | first | 0.0000 | 0.0000 | 0.4427 | 0.4928 | -0.3727 |
| S4 | middle | 0.1189 | 0.1710 | 0.2035 | 0.7179 | -0.5056 |
| S4 | last | 0.1099 | 0.1607 | 0.1832 | 0.7317 | -0.5122 |
| S5 | first | 0.0000 | 0.0000 | 0.1625 | 0.4591 | -0.0757 |
| S5 | middle | 0.1090 | 0.1712 | 0.2252 | 0.6863 | -0.4313 |
| S5 | last | 0.1039 | 0.1544 | 0.1795 | 0.7083 | -0.4721 |

The snippet that computed the table (run from the repo root):

```python
import csv
from pathlib import Path

METRICS = ("approx_kl", "clip_fraction", "entropy", "explained_variance", "mean_reward")
WINDOWS = {"first": (1, 50), "middle": (446, 495), "last": (891, 940)}  # 1-based data rows


def window_means(exp: str, root: Path = Path("data/experiments")) -> dict:
    """Per window and metric: the mean over seeds 0, 1, 2 of the mean over the window's rows."""
    out = {w: {m: 0.0 for m in METRICS} for w in WINDOWS}
    for seed in (0, 1, 2):
        with open(root / exp / f"seed{seed}" / "ppo.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 940
        for w, (lo, hi) in WINDOWS.items():
            part = rows[lo - 1 : hi]
            for m in METRICS:
                out[w][m] += sum(float(r[m]) for r in part) / len(part) / 3
    return out


for exp in ("S0", "S1", "S2", "S3", "S4", "S5"):
    for w, vals in window_means(exp).items():
        print(f"| {exp} | {w} | " + " | ".join(f"{vals[m]:.4f}" for m in METRICS) + " |")
```

### Reading of the PPO metrics

- **The updates are large.** `approx_kl` is 0.05-0.16 in every window that trains the actor
  (0.0548-0.1447 in the table), against the common 0.01-0.02.
- **The zero window of S3-S5 is the critic warmup.** In S3-S5, rows 1-50 are exactly the critic
  warmup (`critic_warmup_steps` 51,200 = 50 updates of 1,024 steps, actor frozen). So
  `approx_kl` and `clip_fraction` are 0 there; that window is not a sign of small updates.
- **The PPO setup is SB3's defaults.** `n_steps` 1,024, `batch_size` 64, `n_epochs` 10: 1,024 /
  64 x 10 = 160 gradient steps per update, on about 12 games. There is no `target_kl`, and
  `ent_coef` is 0.
- **Entropy falls even in S0**, which has almost no wins: from 0.4614 (first) to 0.1544 (middle)
  and 0.1707 (last). The policy grows sure of itself without a signal that would justify it.
- **Reading, not a test:** in S0 the critic most likely predicts how many moves are left. With
  reward `win_loss` and almost every game lost (`mean_reward` -0.9993 to -0.9915), the target is
  -0.99^k for almost every game, where k is the number of moves to the end. So
  `explained_variance` is high (0.9557, 0.9564) with no information about winning. This was not
  tested.

## Part 4: Screening 3 (S6, S7)

Issue: #321. Spec: `docs/specs/2026-11-11-ppo-update-size.md` ("Screening 3: S6 and S7"). Two
variants of S1 that change only the PPO update. S0 and S1 are the reference runs of part 1; they
were not run again. 3 seeds, `steps` 962,560, from scratch, opponents, reward and network as S1.
The runs go one after another on the laptop (8 cores, CPU, 15 GB RAM).

| id | baseline | change | `n_steps` | `batch_size` | `target_kl` | `checkpoint_every` | checkpoints |
|---|---|---|---|---|---|---|---|
| S1 | S0 | (reference) | 1,024 | 64 | null | 96,256 | 10 |
| S6 | S1 | rollout size, at a fixed 16 minibatches per pass | 4,096 | 256 | null | 192,512 | 5 |
| S7 | S1 | early stop of the update by `target_kl` | 1,024 | 64 | 0.03 | 96,256 | 10 |

- `experiments/S6.json`: 160 gradient steps per update as in S1 (16 minibatches x 10 passes), on
  4 times the data. `checkpoint_every` changes only because 96,256 is not a multiple of 4,096;
  192,512 is 47 rollouts, so S6 has 5 checkpoints, on every second checkpoint of S1. 962,560 is
  235 rollouts.
- `experiments/S7.json`: `target_kl` 0.03. MaskablePPO stops an update when the KL of one
  minibatch is above 1.5 x 0.03 = 0.045. Reason for 0.03: S1's logged `approx_kl` was 0.075,
  0.090, 0.103, 0.114, 0.123 (mean over seeds per fifth of training), so a stop at 0.045 binds
  in every phase of training and should bring the KL of an update toward the common 0.01-0.02;
  0.02 (stop at 0.03) would likely end most updates in the first or second pass, and 0.05 (stop
  at 0.075) would hardly bind early in training.
- Correction to that note (found while checking the trial runs): the logged `approx_kl` is not
  the mean over the whole update. In `sb3_contrib/ppo_mask/ppo_mask.py` the list
  `approx_kl_divs` is reset at the start of each pass (`for epoch in range(self.n_epochs):
  approx_kl_divs = []`), so `approx_kl` in `ppo.csv` is the mean over the minibatches of the
  last pass that ran. For S0-S6 (no early stop) that is the 10th pass, the largest KL of the
  update; for S7 it is the pass in which the stop came, including the minibatch that stopped it,
  so S7's logged `approx_kl` can be above 0.045. `clip_fraction` and `entropy` are means over all
  passes that ran. The S1 numbers above are therefore the KL after 10 passes; the choice of 0.03
  still stops S7 early (see the trial run: `epochs_run` 2-3 after the first updates).

### Commands

Trial runs (before the full runs, one seed, 8,192 steps; 8,192 is a multiple of both rollout
sizes):

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S6.json --out /tmp/quack-trial-321 --seeds 0 --steps 8192 --threads 1
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S7.json --out /tmp/quack-trial-321 --seeds 0 --steps 8192 --threads 1
```

S6:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S6.json --out data/experiments --threads 1
```

S7:

```
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v \
    uv run --group rl python scripts/run_experiment.py \
    --config experiments/S7.json --out data/experiments --threads 1
```

### Run data

Wall time, exit status and `Maximum resident set size` are from `/usr/bin/time -v`; start and end are UTC.

| run | start | end | wall time | exit status | Maximum resident set size (kB) | `--resume` |
|---|---|---|---|---|---|---|
| S6 trial (seed 0, 8,192 steps) | 2026-11-11T11:09:47Z | 2026-11-11T11:13:29Z | 3:41.57 | 0 | 854,336 | no |
| S7 trial (seed 0, 8,192 steps) | 2026-11-11T11:13:45Z | 2026-11-11T11:18:05Z | 4:19.94 | 0 | 816,376 | no |
| S6 | 2026-11-11T11:18:27Z | 2026-11-11T12:23:36Z | 1:05:09 | 0 | 852,400 | no |
| S7 | 2026-11-11T14:31:00Z | 2026-11-11T15:30:03Z | 59:02.36 | 0 | 828,824 | no |

The configs were committed at 2026-11-11T11:09:42Z (`6331803`), before the trial runs. The
sense check after S6 was committed at 2026-11-11T12:25:08Z (`1ce8e7b`), before the S7 run.
S7 started after the owner's decision on #321 to run it as planned (`## Owner: RESUME`, option
1), and after the commit that corrected only the `changes` text of `experiments/S7.json`
(`3387e6d`; no setting changed), so the S7 seeds record that commit.

Planned time per experiment (`experiments/README.md`, "Step budget"): 962,560 / 194.2 + 328 =
5,284.5 s (1:28:05). S6 took 1:05:09; its training took about half of S1's (3,425-3,435 s
against 7,159-7,169 s): an update of 4,096 steps in minibatches of 256 makes the same 160
gradient steps as one of 1,024 steps in minibatches of 64, so S6 makes a quarter of S1's
gradient steps over the budget (235 x 160 = 37,600 against 940 x 160 = 150,400), each on a
larger minibatch. S7 took 59:02; its training took 3,049-3,056 s, also less than half of
S1's: the early stop ends an update after 2.8-2.9 passes on average (see "PPO metrics"), so S7
makes at most 42,176-43,424 gradient steps over the budget (the passes run, times 16; the pass
in which the stop comes is cut short), about 29% of S1's.

Per seed (`done.json` and `config.json`):

| experiment | seed | `steps` in `done.json` | `train_seconds` | `git_commit` |
|---|---|---|---|---|
| S6 | 0 | 962,560 | 3425.033 | `6331803` |
| S6 | 1 | 962,560 | 3435.388 | `6331803` |
| S6 | 2 | 962,560 | 3434.329 | `6331803` |
| S7 | 0 | 962,560 | 3048.918 | `3387e6d` |
| S7 | 1 | 962,560 | 3055.869 | `3387e6d` |
| S7 | 2 | 962,560 | 3054.798 | `3387e6d` |

sha256 of the `final_eval.csv` files:

| file | sha256 |
|---|---|
| `data/experiments/S6/seed0/final_eval.csv` | `9612e0790b10711c95b8a66b2d3fa8dc0ac29a8e07aa7f73bbc30d85d7444aff` |
| `data/experiments/S6/seed1/final_eval.csv` | `70731df8466e02412debed2cff65ddbc13db43a68393859a25a5d231283c45ee` |
| `data/experiments/S6/seed2/final_eval.csv` | `6986f80057dce556ebf605ae87ead422ab1f467a21c09faf60cb74f35c736664` |
| `data/experiments/S7/seed0/final_eval.csv` | `a5f617f2d20ef702acbe7c050ec9d4df95440f221b727c16e8d6a9a2f728bdac` |
| `data/experiments/S7/seed1/final_eval.csv` | `514568d48f792cb328782a996a046c9204eaeaf79db3aa7826efabf608db66a6` |
| `data/experiments/S7/seed2/final_eval.csv` | `d16531c9a516b55be6a6d3ad6f60e0e9a61778b4d45d345611a06f287c6b2298` |

### Final tables

The `greedy` rows of the three `final_eval.csv` files of each experiment, copied unchanged
(`seed` added from the folder name). The score uses the rows against the three presets; the
`bot:random` rows are reported, not scored.

#### S6

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 0 | 962560 | bot:random | greedy | 200 | 164 | 19 | 17 | 0.8675 | 0.8135199355916115 | 0.9076287495210976 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 1 | 962560 | bot:random | greedy | 200 | 181 | 8 | 11 | 0.925 | 0.8799563897637055 | 0.954025082815618 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 3 | 2 | 195 | 0.02 | 0.0078044264163494685 | 0.050287086905826436 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 0 | 200 | 0.0 | 1.734723475976807e-18 | 0.018845326377266575 |
| 2 | 962560 | bot:random | greedy | 200 | 154 | 15 | 31 | 0.8075 | 0.747271896634225 | 0.856138227643756 |

#### S7

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 3 | 0 | 197 | 0.015 | 0.00511423779325831 | 0.04316572879269026 |
| 0 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 2 | 5 | 193 | 0.0225 | 0.009239825338271078 | 0.0537574613520185 |
| 0 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 0 | 1 | 199 | 0.0025 | 0.0002610559935489268 | 0.023490043751831318 |
| 0 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 26 | 0 | 174 | 0.13 | 0.0902820227966932 | 0.18366351872248407 |
| 1 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 15 | 5 | 180 | 0.0875 | 0.055712202024730345 | 0.13483519223651458 |
| 1 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 15 | 7 | 178 | 0.0925 | 0.05967117957918944 | 0.14068776141828282 |
| 1 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 2 | 962560 | bot:topchip-draw20-pts6 | greedy | 200 | 86 | 9 | 105 | 0.4525 | 0.385060585428547 | 0.5217297205772933 |
| 2 | 962560 | bot:spendmost-draw20-pts6 | greedy | 200 | 86 | 11 | 103 | 0.4575 | 0.3899055046923899 | 0.5266963480496778 |
| 2 | 962560 | bot:blackpurple-draw20-pts6 | greedy | 200 | 54 | 5 | 141 | 0.2825 | 0.22465831833539887 | 0.3485393986387121 |
| 2 | 962560 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |

### Scores

Score = mean of `win_rate` over the 9 `greedy` rows against `bot:topchip-draw20-pts6`,
`bot:spendmost-draw20-pts6` and `bot:blackpurple-draw20-pts6` (3 seeds x 3 presets). S0 and S1
are the reference rows from part 1. The snippet is the `score` function of part 1.

| experiment | score |
|---|---|
| S0 (reference, part 1) | 0.0036 |
| S1 (reference, part 1) | 0.0011 |
| S6 | 0.0022 |
| S7 | 0.1714 |

Unrounded: S6 = 0.0022222222222222222, S7 = 0.1713888888888889. Per seed (mean over the three
presets): S7 seed 0 0.0133, seed 1 0.1033, seed 2 0.3975.

### Learning curves

Per checkpoint `step` of `eval.csv`: the mean of `win_rate` over the 9 `greedy` rows against
the three presets (3 seeds x 3 presets, 50 games each). S1 is the reference column from part 1.
S6 has a checkpoint only on every second step of S1 (`-`: no checkpoint); S7 has the
checkpoints of S1.

| step | S1 | S6 | S7 |
|---|---|---|---|
| 96,256 | 0.0167 | - | 0.0600 |
| 192,512 | 0.0100 | 0.0589 | 0.0422 |
| 288,768 | 0.0244 | - | 0.1344 |
| 385,024 | 0.0022 | 0.0178 | 0.1533 |
| 481,280 | 0.0133 | - | 0.2267 |
| 577,536 | 0.0000 | 0.0144 | 0.0389 |
| 673,792 | 0.0000 | - | 0.0867 |
| 770,048 | 0.0056 | 0.0011 | 0.1778 |
| 866,304 | 0.0078 | - | 0.1244 |
| 962,560 | 0.0000 | 0.0011 | 0.1667 |

### Win rate against `bot:random`

Per checkpoint `step` of `eval.csv`: the mean of `win_rate` over the 3 `greedy` rows against
`bot:random` (3 seeds, 50 games each). `bot:random` is one of the seven training opponents of
S1, S6 and S7.

| step | S1 | S6 | S7 |
|---|---|---|---|
| 96,256 | 0.9233 | - | 0.9967 |
| 192,512 | 0.8467 | 0.9433 | 0.9633 |
| 288,768 | 0.8400 | - | 1.0000 |
| 385,024 | 0.8733 | 0.9667 | 1.0000 |
| 481,280 | 0.9667 | - | 1.0000 |
| 577,536 | 0.9333 | 0.9500 | 1.0000 |
| 673,792 | 0.9567 | - | 0.9933 |
| 770,048 | 0.9067 | 0.8933 | 0.9867 |
| 866,304 | 0.8867 | - | 1.0000 |
| 962,560 | 0.7300 | 0.8733 | 1.0000 |

The snippet that computed both curves (run from the repo root):

```python
import csv
from pathlib import Path

PRESETS = ("bot:topchip-draw20-pts6", "bot:spendmost-draw20-pts6", "bot:blackpurple-draw20-pts6")


def curve(exp: str, opponents: tuple, root: Path = Path("data/experiments")) -> dict:
    """Per checkpoint step: the mean greedy win rate over seeds 0, 1, 2 and the given opponents."""
    by_step = {}
    for seed in (0, 1, 2):
        with open(root / exp / f"seed{seed}" / "eval.csv", newline="") as f:
            for row in csv.DictReader(f):
                if row["mode"] == "greedy" and row["opponent"] in opponents:
                    by_step.setdefault(int(row["step"]), []).append(float(row["win_rate"]))
    return {s: sum(v) / len(v) for s, v in sorted(by_step.items()) if len(v) == 3 * len(opponents)}


presets = {exp: curve(exp, PRESETS) for exp in ("S1", "S6", "S7")}
random_bot = {exp: curve(exp, ("bot:random",)) for exp in ("S1", "S6", "S7")}
```

Per seed (greedy, from the same `eval.csv` rows), the mean over the three presets per
checkpoint:

| experiment | seed | 192,512 | 385,024 | 577,536 | 770,048 | 962,560 |
|---|---|---|---|---|---|---|
| S6 | 0 | 0.0333 | 0.0133 | 0.0333 | 0.0000 | 0.0000 |
| S6 | 1 | 0.1433 | 0.0233 | 0.0000 | 0.0033 | 0.0000 |
| S6 | 2 | 0.0000 | 0.0167 | 0.0100 | 0.0000 | 0.0033 |

S7 per seed, the same way, at all ten checkpoints:

| seed | 96,256 | 192,512 | 288,768 | 385,024 | 481,280 | 577,536 | 673,792 | 770,048 | 866,304 | 962,560 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.0000 | 0.0533 | 0.2267 | 0.2000 | 0.2733 | 0.0533 | 0.0200 | 0.0733 | 0.1733 | 0.0067 |
| 1 | 0.0733 | 0.0333 | 0.1167 | 0.1700 | 0.1900 | 0.0400 | 0.0500 | 0.2000 | 0.0067 | 0.1000 |
| 2 | 0.1067 | 0.0400 | 0.0600 | 0.0900 | 0.2167 | 0.0233 | 0.1900 | 0.2600 | 0.1933 | 0.3933 |

### PPO metrics

Per experiment and window: the mean over seeds 0, 1, 2 of the mean over the window's rows of
`data/experiments/<exp>/seed<k>/ppo.csv`. The windows are set by the `steps` column (the step
count at the end of an update), so they cover the same share of training for both rollout
sizes: first = steps 1-51,200, middle = 455,681-506,880, last = 911,361-962,560. For S0 and S1
(1,024 steps per row) these are rows 1-50, 446-495 and 891-940, the windows of part 3; for S6
(4,096 steps per row) they hold 12, 12 and 13 rows; S7 has S1's rows. S0 and S1 have no
`epochs_run` column (`-`). `approx_kl` is the mean KL of the last pass of each update (see the
correction above); for S7 that is the pass in which the stop came.

| experiment | window | rows | `mean_reward` | `approx_kl` | `clip_fraction` | `entropy` | `explained_variance` | `epochs_run` |
|---|---|---|---|---|---|---|---|---|
| S0 | first | 50 | -0.9993 | 0.0572 | 0.2328 | 0.4614 | 0.6754 | - |
| S0 | middle | 50 | -0.9915 | 0.1447 | 0.1526 | 0.1544 | 0.9557 | - |
| S0 | last | 50 | -0.9964 | 0.1213 | 0.1517 | 0.1707 | 0.9564 | - |
| S1 | first | 50 | -0.7614 | 0.0548 | 0.2458 | 0.5384 | 0.7029 | - |
| S1 | middle | 50 | -0.7435 | 0.1094 | 0.2166 | 0.2925 | 0.8839 | - |
| S1 | last | 50 | -0.7674 | 0.1133 | 0.1999 | 0.2583 | 0.8669 | - |
| S6 | first | 12 | -0.7783 | 0.0196 | 0.1778 | 0.7156 | 0.3136 | 10.0000 |
| S6 | middle | 12 | -0.6895 | 0.0484 | 0.1409 | 0.2684 | 0.9162 | 10.0000 |
| S6 | last | 13 | -0.7831 | 0.0462 | 0.1209 | 0.2056 | 0.8992 | 10.0000 |
| S7 | first | 50 | -0.6639 | 0.0287 | 0.1262 | 0.4709 | 0.7186 | 3.8067 |
| S7 | middle | 50 | -0.3709 | 0.0241 | 0.0590 | 0.1586 | 0.7610 | 2.8400 |
| S7 | last | 50 | -0.4402 | 0.0272 | 0.0519 | 0.1348 | 0.7999 | 2.6867 |

`mean_reward` of S6 per tenth of its 235 updates (23 rows each, the last 5 rows left out), per
seed:

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | -0.719 | -0.708 | -0.754 | -0.759 | -0.710 | -0.717 | -0.720 | -0.762 | -0.748 | -0.720 |
| 1 | -0.732 | -0.572 | -0.555 | -0.688 | -0.678 | -0.728 | -0.760 | -0.772 | -0.754 | -0.750 |
| 2 | -0.830 | -0.688 | -0.750 | -0.736 | -0.792 | -0.703 | -0.708 | -0.776 | -0.711 | -0.754 |

S7 per tenth of its 940 updates (94 rows each), per seed: `mean_reward`, then `epochs_run`.
Over the whole run S7 ran 2.80, 2.88 and 2.89 passes per update (seeds 0, 1, 2; min 1, max
10; 10, 8 and 9 updates ran all 10 passes), and played 8.5-8.8 games per update (about 118
moves per game; S1 12.3-12.6 games, about 82 moves).

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | -0.662 | -0.710 | -0.529 | -0.529 | -0.481 | -0.443 | -0.656 | -0.630 | -0.472 | -0.391 |
| 1 | -0.675 | -0.648 | -0.626 | -0.439 | -0.447 | -0.580 | -0.643 | -0.442 | -0.560 | -0.590 |
| 2 | -0.605 | -0.541 | -0.550 | -0.563 | -0.570 | -0.537 | -0.462 | -0.300 | -0.349 | -0.308 |

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 3.39 | 3.05 | 2.63 | 2.65 | 2.78 | 2.82 | 2.96 | 2.65 | 2.41 | 2.70 |
| 1 | 3.90 | 3.50 | 2.71 | 3.41 | 2.91 | 2.79 | 2.33 | 2.29 | 2.53 | 2.38 |
| 2 | 3.14 | 3.00 | 2.72 | 2.73 | 3.04 | 3.14 | 2.34 | 2.72 | 2.91 | 3.12 |

The snippet that computed the PPO metrics table (run from the repo root):

```python
import csv
from pathlib import Path

METRICS = ("mean_reward", "approx_kl", "clip_fraction", "entropy", "explained_variance", "epochs_run")
WINDOWS = {"first": (0, 51_200), "middle": (455_680, 506_880), "last": (911_360, 962_560)}


def window_means(exp: str, root: Path = Path("data/experiments")) -> dict:
    """Per window and metric: the mean over seeds 0, 1, 2 of the mean over the window's rows
    (the rows with lo < steps <= hi)."""
    out = {w: {} for w in WINDOWS}
    for seed in (0, 1, 2):
        with open(root / exp / f"seed{seed}" / "ppo.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        assert int(rows[-1]["steps"]) == 962_560
        for w, (lo, hi) in WINDOWS.items():
            part = [r for r in rows if lo < int(r["steps"]) <= hi]
            for m in METRICS:
                if m in part[0]:
                    out[w][m] = out[w].get(m, 0.0) + sum(float(r[m]) for r in part) / len(part) / 3
            out[w]["rows"] = len(part)
    return out


for exp in ("S0", "S1", "S6", "S7"):
    for w, vals in window_means(exp).items():
        cells = [f"{vals[m]:.4f}" if m in vals else "-" for m in METRICS]
        print(f"| {exp} | {w} | {vals['rows']} | " + " | ".join(cells) + " |")
```

### Sense check after S6

S6 does not make sense as an improvement, and one part of it is implausible in the sense of
`experiments/README.md`: **the policy gets worse while training.** The preset curve falls from
0.0589 at the first checkpoint (192,512) to 0.0011 at the last two (770,048 and 962,560), and
the fall is not noise of one checkpoint: seed 1 won 0.1433 of 150 greedy games against the
presets at 192,512 (in S1 no seed reached that at any checkpoint) and then 0.0233, 0.0000,
0.0033, 0.0000. The same seed's training reward against its own seven-opponent mix shows it
too: `mean_reward` rose from -0.732 (first tenth) to -0.555 (third tenth) and fell back to
-0.750 (last tenth), so it lost what it had learned on the objective it trains on, not only on
the presets. Against `bot:random` S6 also ends lower than its best (0.9667 at 385,024, 0.8733
at the end), as S1 did (0.9667 at 481,280, 0.7300 at the end). The rest looks plausible: the
training took half the time and S6 made a quarter of S1's gradient steps (see "Run data"); the
KL of the 10th pass is less than half of S1's (0.0196 / 0.0484 / 0.0462 against 0.0548 /
0.1094 / 0.1133) and `clip_fraction` is lower, as expected for larger minibatches on more data;
entropy falls more slowly early (0.7156 against 0.5384 in the first window) and ends below S1
(0.2056 against 0.2583). The final score, 0.0022, is at the floor like S0 (0.0036) and S1
(0.0011). The games per update are about 37 (mean of the `games` column, 36.7-38.0 per seed),
not the 50 the spec expected from S1's 12.6: S6's games are longer on average (about 109 moves
per game against 81). Smaller updates alone did not stop the decline: the KL of S6 is already
well below S1's, and the policy still forgets. Following the issue's constraint, S7 is not
started; this goes to the owner first.

The owner read this finding on #321 and decided to run S7 as planned (`## Owner: RESUME`,
option 1). S7 ran after it (see "Run data").

### Sense check after S7

S7 makes sense as an improvement, with two things said plainly: its learning curve swings
widely, and its score rests mostly on one seed. The direction is plausible and shows up in
three places that do not depend on each other: the greedy win rate against the presets (score
0.1714 against S1's 0.0011 and S0's 0.0036; S7's preset curve is above S1's at every one of
the ten checkpoints), the win rate against `bot:random` (1.0000 at the end and at least 0.9633
at every checkpoint, where S1 ends at 0.7300), and S7's own training reward (`mean_reward`
-0.6639 / -0.3709 / -0.4402 in the three windows against S1's -0.7614 / -0.7435 / -0.7674).
The PPO metrics fit the change: the stop ends an update after 2.7-3.8 passes on average
(`epochs_run` by window), so the logged KL of the last pass stays at 0.024-0.029, below the
0.045 at which the stop comes, where S1's 10th pass reaches 0.11; `clip_fraction` is a
quarter of S1's late in training (0.0519 against 0.1999). Entropy ends lower than S1's (0.1348
against 0.2583) and `explained_variance` is lower (0.7999 against 0.8669); both fit a policy
that wins more often and a value net that gets about 29% of S1's gradient steps (the stop
cuts the value updates too, since policy and value share one loss). What is not settled by
these runs:

- **Large swings between checkpoints.** The mean curve rises to 0.2267 at 481,280, falls to
  0.0389 at 577,536 and climbs back to 0.1667. Per seed the swings are far larger than the
  noise of 150 games (about 0.03 at a win rate of 0.2): seed 0 goes 0.2733 -> 0.0533 -> 0.0200
  and ends at 0.0067; all three seeds drop at 577,536 at once. The checkpoint games use the
  same chance seed at every step, so the drop is not a change of deals; the training reward
  does not show a common drop in that tenth. I have no explanation for the common timing; it
  may be chance with three seeds. The policy is not stable: a final score taken at another
  checkpoint could be much lower or higher (mean of the last five checkpoints 0.1189).
- **Seed spread.** The per-seed scores are 0.0133, 0.1033 and 0.3975: seed 2 gives about 77%
  of the sum. Seed 0 ends at the floor of S1, after reaching 0.2733 at 481,280. Seed 2 still
  rises at the end (0.3933 at the last checkpoint, 0.3975 in the 200-game final evaluation).
- **Longer games.** S7 plays about 118 moves per game (8.5-8.8 games per update) against S1's
  about 82. Its policy plays the game differently, not only better; I did not look into how.

Nothing here is implausible in the sense of the README; the swings and the seed spread are
the reason not to read the score as a precise number.

### Suggestion to the owner

S7 looks better than S1; S6 does not. This is a suggestion, not the result of a rule.

- **S7 against S1, S0 and S6.** S7 has the highest score of the three screenings (the best
  before was S5, a BC start, at 0.0517) and is the first arm from scratch that rises clearly
  off the floor on the presets: its curve is above S1's at every checkpoint, its final
  score is 0.1714 against 0.0011 (S1), 0.0036 (S0) and 0.0022 (S6), it ends at 1.0000 against
  `bot:random`, and its own training reward is higher than S1's in every window. The step from
  S1 to S7 is one change (`target_kl` 0.03), so the gain belongs to that change.
- **S6 against S1.** S6 ends at the floor like S1 and gets worse while training (sense check
  after S6). More data per update with 10 passes did not help.
- **S6 against S7.** Both make far fewer gradient steps than S1 (S6 25%, S7 about 29%), and
  both have smaller KL than S1, so neither "fewer gradient steps" nor "smaller KL in the last
  pass" alone explains why S7 learns and S6 does not. What differs is how often each sample is
  reused: S6 still runs 10 passes over each rollout, S7 about 3. A reading that fits both runs:
  the many passes over the same rollout, not the update size as such, are what hurt S0, S1 and
  S6. This is a guess from two runs, not tested.
- **What I suggest.** Take `target_kl` 0.03 (S7) as the PPO update setting for the next step
  instead of S1's, but not straight into a long run: the swings and the seed spread mean that
  the 0.17 can be far off for one seed. Before L, a run that checks how stable S7 is would
  tell more than a further variant: more seeds of S7, or S7 with the rest of the update
  unchanged and fewer passes (`n_epochs` 3 instead of 10, without `target_kl`) to test the
  reuse reading above. S7's setting with a BC start (as S5) was not tried. All of these are
  outside this issue.

## Part 6: Long run L1

Issue: #326. Spec: `docs/specs/2026-11-29-wrap-up-and-roadmap.md` (R1). `experiments/L1.json` is S11
(B2 start, reward `margin`, the three presets, `target_kl` 0.03, seeds 0-3) with the long-run
budget: `steps` 4,235,264 and `checkpoint_every` 192,512 (`experiments/README.md`, "Long-run
budget (L1)"). The run was named L until its folder was renamed to L1 on 2026-11-29; its log
`data/experiments/run_long.log` and the `git_commit` of its seeds are from that time. The
rename changed only `config.id` in each seed's `config.json` (evidence:
`docs/evidence/326-l1-data.md`). The decision rule was committed before the run ("Decision rule
for L1" in `experiments/README.md`). The numbers below are recomputed from `eval.csv` and
`final_eval.csv`; no new run was made.

### Commands

```
scripts/run_long.sh
```

The script ran a trial (all 4 seeds, 8,192 steps, to a temporary folder), then the full run with
`run_experiment.py --config experiments/L.json --out data/experiments --threads 1` (the config
path of that time) under `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0
/usr/bin/time -v`, then the reproducibility check against S11 and the agents.

### Run data

From `data/experiments/run_long.log` (start and end UTC; peak RSS is the largest single process,
peak memory the `memory.peak` of the whole scope):

| run | start | end | wall time | exit code | peak RSS (kB) | peak memory (kB) | `--resume` |
|---|---|---|---|---|---|---|---|
| trial (seeds 0-3, 8,192 steps) | 2026-11-12T14:05:19Z | 2026-11-12T14:14:40Z | 9:21.53 | 0 | 825,256 | 1,806,376 | no |
| L1 (logged as L) | 2026-11-12T14:14:41Z | 2026-11-12T19:17:38Z | 5:02:57 | 0 | 831,820 | 4,279,708 | no |

Planned time (`experiments/README.md`, "Long-run budget (L1)"): 17,041 s at S11's whole-run rate,
18,111 s at its slowest quarter rate, at most 18,360 s. The run took 18,177 s (5:02:57). The
slowest seed (seed 1) trained 4,235,264 steps in 17,746.8 s, 238.6 steps per second, a little
below the 240.1 that set the budget.

Reproducibility check (logged by the script): for each seed, the `ppo.csv` rows up to 962,560
are equal to S11's except `wall_seconds` (940 rows each). The `eval.csv` rows of the five
checkpoints 192,512 ... 962,560 are equal to S11's rows at the same steps as well (40 rows per
seed, no difference), so L1's first 962,560 steps are S11 and the part beyond is what L1 adds.

Per seed (`done.json` and `config.json`):

| seed | `steps` in `done.json` | `train_seconds` | `git_commit` |
|---|---|---|---|
| 0 | 4,235,264 | 17353.466 | `0351b76` |
| 1 | 4,235,264 | 17746.831 | `0351b76` |
| 2 | 4,235,264 | 17325.956 | `0351b76` |
| 3 | 4,235,264 | 17310.852 | `0351b76` |

sha256 of the `final_eval.csv` files (the same before and after the rename):

| file | sha256 |
|---|---|
| `data/experiments/L1/seed0/final_eval.csv` | `60192d80a0245f03ee6f3d1df22a399f0b08af35f9a9c2a4f4f2d776afb96004` |
| `data/experiments/L1/seed1/final_eval.csv` | `364c0c3a61685589ebd7b0054434db64ae84f56acfe72be3e0fd8ad42147c8c7` |
| `data/experiments/L1/seed2/final_eval.csv` | `7eb988fa2830b1d37ad6c6ad33579dd6cb9a5114dcc84eb4b3a4b29cafd2b266` |
| `data/experiments/L1/seed3/final_eval.csv` | `083dae6689f75ed282cdac58bdbf9f3a17e709b09f5644d37ce0b159b1cba4c5` |

### Final table

The `greedy` rows of the four `final_eval.csv` files (the last checkpoint, 4,235,264; 200 games
per opponent), copied unchanged (`seed` added from the folder name). The score uses the rows
against the three presets; the `bot:random` rows are reported, not scored.

| seed | step | opponent | mode | games | wins | draws | losses | win_rate | ci_low | ci_high |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 4235264 | bot:topchip-draw20-pts6 | greedy | 200 | 89 | 4 | 107 | 0.455 | 0.387482193098835 | 0.524213886275119 |
| 0 | 4235264 | bot:spendmost-draw20-pts6 | greedy | 200 | 76 | 6 | 118 | 0.395 | 0.32984101013207967 | 0.46411650840714636 |
| 0 | 4235264 | bot:blackpurple-draw20-pts6 | greedy | 200 | 62 | 10 | 128 | 0.335 | 0.2732408697841632 | 0.40297808792033485 |
| 0 | 4235264 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 1 | 4235264 | bot:topchip-draw20-pts6 | greedy | 200 | 142 | 15 | 43 | 0.7475 | 0.6830136077176042 | 0.8026579557256489 |
| 1 | 4235264 | bot:spendmost-draw20-pts6 | greedy | 200 | 137 | 6 | 57 | 0.7 | 0.6332093162728074 | 0.7592525531762859 |
| 1 | 4235264 | bot:blackpurple-draw20-pts6 | greedy | 200 | 132 | 11 | 57 | 0.6875 | 0.6202382799113926 | 0.7476947226971324 |
| 1 | 4235264 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 2 | 4235264 | bot:topchip-draw20-pts6 | greedy | 200 | 99 | 6 | 95 | 0.51 | 0.44118587678458643 | 0.5784372166878682 |
| 2 | 4235264 | bot:spendmost-draw20-pts6 | greedy | 200 | 106 | 8 | 86 | 0.55 | 0.48075615138475697 | 0.6173593159775166 |
| 2 | 4235264 | bot:blackpurple-draw20-pts6 | greedy | 200 | 107 | 7 | 86 | 0.5525 | 0.483243732084336 | 0.619777508646051 |
| 2 | 4235264 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |
| 3 | 4235264 | bot:topchip-draw20-pts6 | greedy | 200 | 128 | 8 | 64 | 0.66 | 0.5918849552683626 | 0.7220845402909121 |
| 3 | 4235264 | bot:spendmost-draw20-pts6 | greedy | 200 | 121 | 9 | 70 | 0.6275 | 0.5586837387852758 | 0.6915107029885211 |
| 3 | 4235264 | bot:blackpurple-draw20-pts6 | greedy | 200 | 118 | 9 | 73 | 0.6125 | 0.5434671572052228 | 0.6772926443598923 |
| 3 | 4235264 | bot:random | greedy | 200 | 200 | 0 | 0 | 1.0 | 0.9811546736227335 | 1.0 |

### Scores

A seed's final score is the mean `win_rate` of its 3 `greedy` preset rows of `final_eval.csv`;
the run's score is the mean over seeds 0-3. S11 is the reference run of screening 5 (its last
checkpoint, 962,560).

| seed | L1 | S11 | L1 - S11 |
|---|---|---|---|
| 0 | 0.3950 | 0.5175 | -0.1225 |
| 1 | 0.7117 | 0.4983 | +0.2133 |
| 2 | 0.5375 | 0.5958 | -0.0583 |
| 3 | 0.6333 | 0.6225 | +0.0108 |
| mean | 0.5694 | 0.5585 | +0.0108 |

Unrounded: L1 = 0.569375, S11 = 0.5585416666666666. The paired difference over the four seeds is
+0.0108 (standard error 0.0728). The seed spread is larger than S11's (sd 0.136 against 0.060);
the largest seed share is 31% (seed 1).

### Learning curve

Per checkpoint `step` of `eval.csv`: the greedy preset win rate per seed (mean over the 3 presets,
50 games each) and the curve (mean over 4 seeds x 3 presets). The first five rows are S11's
values too (see "Run data"). Against `bot:random` every seed has `win_rate` 1.0 at every
checkpoint.

| step | seed 0 | seed 1 | seed 2 | seed 3 | mean |
|---|---|---|---|---|---|
| 192,512 | 0.5500 | 0.4933 | 0.2400 | 0.5433 | 0.4567 |
| 385,024 | 0.6367 | 0.4300 | 0.3567 | 0.4967 | 0.4800 |
| 577,536 | 0.6133 | 0.5133 | 0.6100 | 0.6000 | 0.5842 |
| 770,048 | 0.5033 | 0.5933 | 0.6567 | 0.6300 | 0.5958 |
| 962,560 | 0.5033 | 0.5067 | 0.6000 | 0.5767 | 0.5467 |
| 1,155,072 | 0.5267 | 0.5767 | 0.5800 | 0.3933 | 0.5192 |
| 1,347,584 | 0.4400 | 0.3333 | 0.3533 | 0.4433 | 0.3925 |
| 1,540,096 | 0.5067 | 0.3367 | 0.5600 | 0.7100 | 0.5283 |
| 1,732,608 | 0.3300 | 0.6500 | 0.5333 | 0.5767 | 0.5225 |
| 1,925,120 | 0.5833 | 0.4800 | 0.5467 | 0.5533 | 0.5408 |
| 2,117,632 | 0.4200 | 0.5300 | 0.5133 | 0.5633 | 0.5067 |
| 2,310,144 | 0.4733 | 0.5733 | 0.5433 | 0.6133 | 0.5508 |
| 2,502,656 | 0.5300 | 0.6800 | 0.4267 | 0.6500 | 0.5717 |
| 2,695,168 | 0.4767 | 0.3300 | 0.6333 | 0.5133 | 0.4883 |
| 2,887,680 | 0.5533 | 0.5100 | 0.6100 | 0.3167 | 0.4975 |
| 3,080,192 | 0.5800 | 0.5800 | 0.5567 | 0.4833 | 0.5500 |
| 3,272,704 | 0.3233 | 0.6033 | 0.4167 | 0.5800 | 0.4808 |
| 3,465,216 | 0.6900 | 0.3367 | 0.5600 | 0.3233 | 0.4775 |
| 3,657,728 | 0.5400 | 0.4500 | 0.4967 | 0.5367 | 0.5058 |
| 3,850,240 | 0.5167 | 0.4567 | 0.5000 | 0.5367 | 0.5025 |
| 4,042,752 | 0.6867 | 0.4967 | 0.6600 | 0.4700 | 0.5783 |
| 4,235,264 | 0.3933 | 0.5700 | 0.5700 | 0.6967 | 0.5575 |

### PPO metrics

Per fifth of the run (by the `steps` column; 827 or 828 updates per seed): the mean over seeds
0-3 of the mean over the fifth's rows of `ppo.csv`. `approx_kl` is the mean KL of the last pass
of each update (part 4); `mean_reward` is the `margin` reward.

| fifth (steps) | rows | `mean_reward` | `approx_kl` | `clip_fraction` | `entropy` | `explained_variance` | `epochs_run` | `games` |
|---|---|---|---|---|---|---|---|---|
| 1 (0-847,052) | 827 | -0.0392 | 0.0223 | 0.0429 | 0.1132 | 0.7083 | 3.2869 | 9.4386 |
| 2 (847,052-1,694,105) | 827 | -0.0334 | 0.0233 | 0.0421 | 0.0991 | 0.7478 | 3.0741 | 9.3062 |
| 3 (1,694,105-2,541,158) | 827 | -0.0029 | 0.0227 | 0.0381 | 0.0850 | 0.7541 | 2.8664 | 9.1297 |
| 4 (2,541,158-3,388,211) | 827 | -0.0484 | 0.0227 | 0.0413 | 0.0942 | 0.7493 | 3.1635 | 9.2494 |
| 5 (3,388,211-4,235,264) | 828 | -0.0222 | 0.0223 | 0.0359 | 0.0781 | 0.7490 | 2.9955 | 9.1467 |

### Decision rule applied

"Decision rule for L1" in `experiments/README.md`, written before the run:

- **Does more training help?** The mean is higher (0.5694 against S11's 0.5585), but only 2 of
  4 seeds are not lower at the last checkpoint than at 962,560: seed 0 0.5033 -> 0.3933 (lower),
  seed 1 0.5067 -> 0.5700, seed 2 0.6000 -> 0.5700 (lower), seed 3 0.5767 -> 0.6967. 3 are
  needed, so **L1 does not help** by the rule.
- **Decline.** The curve is 0.5467 at 962,560 and 0.5025, 0.5783, 0.5575 at the last 3
  checkpoints. It is not below 0.5467 at all three, so the decline rule does not trigger.
- **Agents.** The final checkpoints, as chosen before the run: `agent:l1-seed0` ... `agent:l1-seed3`
  (`data/agents/l1-seed<k>/`). `agent:ppo` is seed 1, the seed with the highest final score
  (0.7117), saved from `data/experiments/L1/seed1` (its final checkpoint, 4,235,264).

### Sense check after L1

L1 makes sense: more than four times S11's training gives the same level, not a better one. The
first 962,560 steps repeat S11 exactly (`ppo.csv` and `eval.csv`), so the comparison is fair and
the rest is what the longer budget adds. The curve rises to about 0.58-0.60 at 577,536 and
770,048 and then stays flat: the mean over the 17 checkpoints after 962,560 is 0.516 (min
0.3925 at 1,347,584, max 0.5783 at 4,042,752), a little below the 0.576 of S11's last four
checkpoints (577,536 ... 962,560), and 12 of these 17 checkpoints are below the value at
962,560. The training metrics show the same plateau: `mean_reward` stays between -0.05 and
0.00 in every fifth, `explained_variance` at about 0.75, `approx_kl` at 0.022-0.023 with about
3 passes per update (the early stop works over the whole run), and entropy falls slowly from
0.113 to 0.078. Against `bot:random` every seed wins every checkpoint game. So the policy has
reached the level of this setup, and further updates move it around that level instead of up.

Things to say plainly:

- **Large swings per seed.** After 962,560 each seed moves between about 0.32 and 0.71 from one
  checkpoint to the next (seed 3: 0.7100 at 1,540,096, 0.3167 at 2,887,680). The noise of 150
  games at a win rate of 0.5 is about 0.04, so these swings are real changes of the policy, as
  in S7 (part 4). The final checkpoint, chosen before the run, is one draw from this: the rule's
  per-seed comparison of the last checkpoint with 962,560 is close to a coin flip for each seed.
- **Seed 1's final score.** Seed 1's last checkpoint scores 0.5700 in `eval.csv` (150 games) and
  0.7117 in `final_eval.csv` (600 games), a gap of about 3 standard errors; for the other seeds
  the two agree within 0.07. The two evaluations use different deals; I have no other
  explanation. `agent:ppo` is seed 1 by the rule (highest final score), but its true level may
  be lower than 0.71.
- **Score against S11.** +0.0108 with a standard error of 0.0728 is no measurable difference.

Nothing here is implausible in the sense of the README: no seed collapses, no metric drifts, and
a plateau with fixed opponents and small updates is what one would expect. The result does not
call for a further long run of this setup.

The snippet that computed the scores, the decision rule and the learning curve (run from the
repo root):

```python
import csv, sys
from pathlib import Path

PRESETS = ("bot:topchip-draw20-pts6", "bot:spendmost-draw20-pts6", "bot:blackpurple-draw20-pts6")
SEEDS = (0, 1, 2, 3)
ROOT = Path("data/experiments")
EXP = "L1"


def greedy(path):
    with open(path, newline="") as f:
        return [r for r in csv.DictReader(f) if r["mode"] == "greedy" and r["opponent"] in PRESETS]


def seed_score(exp, seed):
    rows = greedy(ROOT / exp / f"seed{seed}" / "final_eval.csv")
    assert len(rows) == 3
    return sum(float(r["win_rate"]) for r in rows) / 3


def seed_curve(exp, seed):
    by_step = {}
    for r in greedy(ROOT / exp / f"seed{seed}" / "eval.csv"):
        by_step.setdefault(int(r["step"]), []).append(float(r["win_rate"]))
    assert all(len(v) == 3 for v in by_step.values())
    return {s: sum(v) / 3 for s, v in sorted(by_step.items())}


scores = {k: seed_score(EXP, k) for k in SEEDS}
s11 = {k: seed_score("S11", k) for k in SEEDS}
run, run_s11 = sum(scores.values()) / 4, sum(s11.values()) / 4
print("final score per seed:", {k: round(v, 4) for k, v in scores.items()}, "run", run)
print("S11 per seed:", {k: round(v, 4) for k, v in s11.items()}, "run", run_s11)
curves = {k: seed_curve(EXP, k) for k in SEEDS}
steps = sorted(curves[0])
assert all(sorted(c) == steps for c in curves.values())
last = steps[-1]
not_lower = [k for k in SEEDS if curves[k][last] >= curves[k][962560]]
print("per seed at 962,560 / last:", {k: (round(curves[k][962560], 4), round(curves[k][last], 4)) for k in SEEDS})
print("seeds not lower at the last checkpoint:", not_lower)
print("L1 helps:", run > run_s11 and len(not_lower) >= 3)
mean = {s: sum(curves[k][s] for k in SEEDS) / 4 for s in steps}
print("curve at 962,560:", mean[962560], "last 3:", [round(mean[s], 4) for s in steps[-3:]])
print("decline:", all(mean[s] < mean[962560] for s in steps[-3:]))
best = max(SEEDS, key=lambda k: (scores[k], -k))
print("ppo seed:", best)
for s in steps:
    print(f"| {s:,} | " + " | ".join(f"{curves[k][s]:.4f}" for k in SEEDS) + f" | {mean[s]:.4f} |")
```

The snippet that computed the PPO metrics table:

```python
import csv, sys
from pathlib import Path
ROOT = Path("data/experiments")
EXP = "L1"
METRICS = ("mean_reward", "approx_kl", "clip_fraction", "entropy", "explained_variance", "epochs_run", "games")
N = 4235264
FIFTHS = [(i * N // 5, (i + 1) * N // 5) for i in range(5)]
out = {}
for seed in (0, 1, 2, 3):
    with open(ROOT / EXP / f"seed{seed}" / "ppo.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert int(rows[-1]["steps"]) == N, rows[-1]["steps"]
    for i, (lo, hi) in enumerate(FIFTHS):
        part = [r for r in rows if lo < int(r["steps"]) <= hi]
        for m in METRICS:
            out.setdefault((i, m), []).append(sum(float(r[m]) for r in part) / len(part))
        out.setdefault((i, "rows"), []).append(len(part))
for i, (lo, hi) in enumerate(FIFTHS):
    cells = [f"{sum(out[(i, m)]) / 4:.4f}" for m in METRICS]
    print(f"| {i + 1} ({lo:,}-{hi:,}) | {out[(i, 'rows')][0]} | " + " | ".join(cells) + " |")
# per seed per fifth: mean_reward and entropy
for m in ("mean_reward", "entropy", "epochs_run"):
    for seed in range(4):
        print(m, seed, [round(out[(i, m)][seed], 3) for i in range(5)])
```
