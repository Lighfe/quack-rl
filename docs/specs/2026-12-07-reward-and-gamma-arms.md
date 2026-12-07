# Reward and gamma arms against S11, per-phase entropy, PPO record

Date: 2026-12-07. Source: the owner's tutor session on `docs/learn/l1-ppo-from-bc.md`
(section "Session notes", session 2026-12-07) and the stage review of #330.

## Intent

The tutor session on the L1 explainer gave the owner a set of ideas. This stage acts on the ones
the owner chose:

1. **Does plain win/loss work now?** Before the BC start, the reward `win_loss` gave PPO no usable
   training signal. With the B2 start it may. This is the main question.
2. **Can a better-shaped reward help a little?** Two reward variants against S11's `margin`:
   a squashed margin and a mix of win and margin. A small gain is welcome, but the owner does not
   expect much.
3. **gamma 1.0 as the future default.** The game has a reward only at the end and about 20
   decisions per game. The owner sees gamma 1.0 as the right setting: a small effect, no harm
   expected. The arm checks that it does no harm.
4. **Where is the policy still uncertain?** Per-phase entropy of the PPO models (#334). Any
   change to exploration is decided after its results, in a later stage.
5. **Close the PPO record:** screening record part 5 (#332) and the resume id check (#331).

The arms are not framed as tests of the plateau explanations. They settle the reward and gamma
settings for future PPO runs.

## Goals

- Four arms, each S11 with exactly one change, run with S11's budget and seeds, compared with the
  existing S11 runs by a decision rule written before the runs.
- A written result for each arm, with a conclusion. For R0 the conclusion says whether win/loss
  works from the BC start, with the evidence.
- A `gamma` config field, and the decision whether gamma 1.0 becomes the setting of new configs.
- The per-phase entropy tables of #334.
- The screening record without a gap, and a resume that refuses a run folder of another
  experiment.
- A learning task: the owner goes through the result with `rl-tutor`.

## Non-goals

- An entropy bonus arm (`ent_coef`) or any other exploration change. That waits for #334.
- R3 (`0.5 * win + 0.5 * tanh(m/15)`): it combines R1 and R2 in one arm.
- Reward annealing.
- More seeds or a second round for an arm that looks promising. The owner chose one round with
  4 seeds, knowing that a small gain is not detectable at that size.
- The research items of the session notes: interference between phases in a shared network,
  afterstate values. They stay possible work.
- A new S11 run. The existing S11 run folders are the baseline.

## Anti-goals

- An arm that changes more than one thing against S11.
- A result that reads "R1 is better" on a difference inside the seed noise. With 4 seeds the
  standard error of a paired score difference was about 0.07 (L1 against S11). The record must say
  "no detectable difference" where that is the case.
- Changing what an existing config means. Old configs must give the same run as before.

## Approaches considered

**Order of gamma and the reward arms.**

- (a) All four arms against S11 at once. Fast, and each arm is a clean one-change comparison. The
  reward results come from a gamma 0.99 setup.
- (b) Gamma first; if not worse, S11 + gamma 1.0 becomes the baseline of the reward arms. The
  reward results hold for the kept setup, but it takes one more round.

The owner chose (a). The gamma effect is expected to be small, so it likely does not change which
reward is best, and the R0 answer comes sooner.

**Run size.**

- (A) 4 seeds per arm, one round.
- (B) 8 seeds per arm plus S11 seeds 4-7: about 2.5 times the cost, and still too coarse for a
  gain of about 0.01.
- (C) Two rounds: (A), then more seeds only for an arm that looks good.

The owner chose (A): R0 is answered at this size, gamma needs only "not worse", and a small gain
from R1 or R2 is recorded as not detectable.

## Design

### The arms (screening 6)

All four are copies of `experiments/S11.json` with one change. Same budget (`steps` 962,560,
S11's `checkpoint_every`), seeds 0-3, the B2 start (`init_from_bc`
`data/experiments/B2/seed{seed}/model.pt`), `critic_warmup_steps` 51,200, `n_steps` 1024,
`batch_size` 64, `target_kl` 0.03, the three presets as opponents. `baseline` is `S11`.

| Arm | Change against S11 | Question |
|---|---|---|
| S12 | `gamma` 1.0 (S11 uses SB3's default 0.99) | Does gamma 1.0 do no harm? |
| S13 | `reward` `win_loss` (R0) | Does win/loss work from the BC start? |
| S14 | `reward` `margin_tanh` (R1): `tanh(m / 15)` | Does a squashed margin help? |
| S15 | `reward` `win_margin` (R2): `0.5 * w + 0.5 * clip(m / 40, -1, 1)` | Does a win/margin mix help? |

`m` is own points minus the best other seat's points (as in `margin_reward`); `w` is +1, 0 or -1
as in `reward` (`src/quack_rl/rl/reward.py`). The arm ids S12-S15 and the reward names are
planner calls; the engineer may pick other names if the record and configs agree.

Why 15 in R1: between presets the median margin is 7 and the 95th percentile 20 (bot baseline
tournament, `seats.parquet`, from the session notes). With 15, a margin of 20 gives about 0.87,
so typical margins stay in the steep part of tanh. Why 40 in R2: it is the existing
`MARGIN_SCALE`, so R2 is exactly half `win_loss` plus half `margin`.

### Code changes

- `src/quack_rl/rl/reward.py`: two new functions and two new entries in `REWARDS`
  (`margin_tanh`, `win_margin`). The existing entries do not change. The 15 is a named constant
  with a docstring that gives its source, like `MARGIN_SCALE`.
- `src/quack_rl/rl/experiment.py`: the `reward` literal gets the two new names. A new field
  `gamma: float = 0.99`, valid in (0, 1]. A config that does not set it keeps 0.99, so every old
  config gives the same run as before.
- `src/quack_rl/rl/ppo_run.py`: `MaskablePPO(..., gamma=config.gamma)` for a new run. On a resume
  the stored config is compared as today, so a resume with another gamma is refused.
- `gae_lambda` stays at SB3's default (0.95) in all arms.
- Tests: the reward values on synthetic final states (both new rewards: sign, range, the 15 and
  40 scales, a draw); the `gamma` field (default, bounds, passed to the model).

### Runs

- One script runs the four arms one after another (as `scripts/run_s9_s11.sh` did), each with the
  memory cap of "Memory-heavy jobs" in `docs/team/software-engineer.md`, a short trial first, and
  a log with start, end, exit code, wall time and peak memory.
- Time estimate from the measured 4-seed rate of S11 (240.1 steps per second per training, in
  `tests/test_experiment_configs.py::test_long_run_budget`) plus S11's final evaluation (471 s):
  about 75 min per arm, about 5 h for all four. The engineer checks the estimate against the
  trial before the full runs.
- The run folders are `data/experiments/S12/` to `S15/` (not in git).

### Decision rule (committed with the configs, before any full run)

The score is as in screening 5: the mean greedy `win_rate` over 4 seeds x 3 presets in
`final_eval.csv`. S11's score is 0.5585. The paired difference of an arm is the mean over seeds
0-3 of (arm seed k score - S11 seed k score); its standard error (SE) is the standard deviation
of the 4 per-seed differences divided by 2.

- **Decline (all arms).** As in screening 5: the preset curve (mean greedy `win_rate` over seeds
  x presets in `eval.csv`) at the last checkpoint is not below the one at the first checkpoint.
  An arm that fails it goes to the owner before its result is used.
- **R0 (S13) works** when both hold: its score is above the 4-seed mean of the B2 start level (the
  greedy preset win rate of B2 seeds 0-3 in their `final_eval.csv`), and it passes the decline
  check. Otherwise R0 does not work from this start, and the record says which part failed.
  R0 is also compared with S11 like the other arms.
- **Against S11 (all arms).** "Clearly better" when the paired difference is above 2 SE; "clearly
  worse" when it is below -2 SE; otherwise "no detectable difference".
- **gamma (S12).** gamma 1.0 becomes the setting of new PPO configs unless S12 is clearly worse
  than S11 or fails the decline check. The field default stays 0.99 either way (anti-goal: old
  configs keep their meaning); new configs write `gamma` explicitly.
- **Also reported, not part of the rule:** the sampled win rate of each arm (`final_eval.csv`,
  mode sampled) against S11's; `explained_variance` over training (`ppo.csv`); the gradient steps
  per seed; the per-seed scores, so a single seed that carries an arm is visible.
- The sense check of "Sense check after a screening" in `experiments/README.md` is written as
  usual.

The engineer may sharpen the wording when committing the rule, but not loosen it, and the rule is
in git before the first full run.

### Result record

A new part 7 "Screening 6: reward and gamma arms" in `docs/analysis/2026-11-screening.md`, in the
form of part 6: run data, final tables, scores, curves, the decision rule applied, the sense
check, and per arm a written conclusion. For an arm that misses its bar the conclusion says why
as far as known, with the evidence (files, runs, numbers), as the "Learning work" rule in
`AGENTS.md` asks. A "**Result**" line goes under screening 6 in `experiments/README.md`.

### Per-phase entropy (#334)

As written in #334. It runs on L1 and S11 checkpoints and does not depend on the arms. If the
arms are done first, running it also on the last checkpoints of S12-S15 is welcome but not
required.

### PPO record (#332, #331)

As written in their issues. #332 adds part 5 of the screening record, so the record runs 1 to 7
without a gap after this stage. #331 does not depend on anything here.

### Learning task

After the result record: a short explainer section on what the four arms showed and why, for an
`rl-tutor` session with the owner. It goes into `docs/learn/l1-ppo-from-bc.md` as a new section
after section 4 (the reward) or as its own doc in `docs/learn/`, the engineer's call. It also
fixes the two doc errors the 2026-12-07 session found (section 9 says no sampled L1 win rates
exist; section 7 and plateau explanation 1 say the B2 start "was meant to be flat"). The owner
goes through it with `rl-tutor`; that session is the owner's, not an issue step.

## Constraints

- The memory cap of "Memory-heavy jobs" in `docs/team/software-engineer.md` for every run and for
  the 2.5 GB dataset in #334.
- Run folders are not in git; records name the folders they read.
- Numbers in records come from the runs only.
- The S11 run folders (`data/experiments/S11/seed0` to `seed3`) are read only.

## Left to the builder

- The exact names of the arms, the reward entries and the run script, if the record and configs
  agree.
- Where the learning section goes (see above).
- The trial size of the run script.
