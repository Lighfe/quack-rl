# Reward and gamma arms against S11 Implementation Plan

> **For agentic workers:** this plan is not executed directly. Each task becomes one GitHub issue
> in `docs/task-template.md` format and runs through the loop of `docs/process.md`. Do not use
> subagent-driven-development or executing-plans (`AGENTS.md`). Steps use checkbox (`- [ ]`)
> syntax.

**Goal:** Four PPO arms (S12 gamma 1.0, S13 `win_loss`, S14 `margin_tanh`, S15 `win_margin`), each
S11 with one change, run with S11's budget and compared with S11 by a rule written before the runs,
plus the result record and a learning section.

**Architecture:** Two reward functions join the `REWARDS` table in `src/quack_rl/rl/reward.py`;
`ExperimentConfig` gets a `gamma` field passed to `MaskablePPO`. Four configs in `experiments/`,
one run script, a decision rule in `experiments/README.md`, the result as part 7 of
`docs/analysis/2026-11-screening.md`.

**Tech Stack:** Python, pydantic, sb3-contrib `MaskablePPO`, pytest via `uv run --with pytest pytest`.

**Spec:** `docs/specs/2026-12-07-reward-and-gamma-arms.md`

Existing issues in the same stage (not tasks of this plan): #334 per-phase entropy, #332
screening record part 5, #331 resume id check.

## Global Constraints

- Each arm is S11 (`experiments/S11.json`) with exactly one change; `config_diff(arm, S11)` names
  only that change.
- Budget as S11: `steps` 962,560, `checkpoint_every` 96,256, seeds 0-3, B2 start, `critic_warmup_steps` 51,200, `n_steps` 1024, `batch_size` 64, `target_kl` 0.03, the three presets.
- `gamma` defaults to 0.99; old configs give the same run as before. `gae_lambda` stays at SB3's 0.95.
- R1: `tanh(m / 15)`. R2: `0.5 * w + 0.5 * clip(m / 40, -1, 1)`. `m` = own points minus the best other seat's points; `w` = +1/0/-1 as `reward`.
- Every run and the 2.5 GB dataset under the memory cap of "Memory-heavy jobs" in `docs/team/software-engineer.md`.
- The decision rule is in git before the first full run; it may be sharpened, not loosened.
- Numbers in records come from the runs only; records name the run folders they read. S11 run folders are read only.
- Test command: `uv run --with pytest pytest` (full, before `## Engineer: DONE`); `-m "not slow"` while working.

## Review Focus

- A config that does not write `gamma` (every old config): it must load with 0.99 and
  `config_diff` with S11 must stay empty for gamma. Test in Task 1.
- A resume of a run folder with a different `gamma` than the passed config: it must be refused, as
  any other setting change. Test in Task 1.
- A draw (equal points) under `win_margin`: gives 0.0, not a half win. Test in Task 1.
- Very large margins under both new rewards: stay inside [-1, 1]. Test in Task 1.
- An arm config that changes two things by accident (for example `gamma` written as 0.99 in a
  reward arm is harmless, but a changed `steps` is not): pinned by the expected diff in
  `tests/test_experiment_configs.py`. Test in Task 2.

---

### Task 1: Reward options `margin_tanh` and `win_margin`, and the `gamma` config field

**Files:**
- Modify: `src/quack_rl/rl/reward.py`
- Modify: `src/quack_rl/rl/experiment.py` (`reward` literal, new `gamma` field)
- Modify: `src/quack_rl/rl/ppo_run.py` (`MaskablePPO(..., gamma=config.gamma)` for a new run)
- Test: `tests/test_rl_margin_reward.py`, `tests/test_experiment.py`, `tests/test_rl_ppo_run.py`

**Interfaces:**
- Produces: `TANH_MARGIN_SCALE: float = 15.0` (docstring: source is the bot baseline tournament,
  median margin 7, p95 20 between presets); `margin_tanh_reward(final_state: GameState, seat: str) -> float`;
  `win_margin_reward(final_state: GameState, seat: str) -> float`;
  `REWARDS == {"win_loss": reward, "margin": margin_reward, "margin_tanh": margin_tanh_reward, "win_margin": win_margin_reward}`;
  `ExperimentConfig.reward: Literal["win_loss", "margin", "margin_tanh", "win_margin"]`;
  `ExperimentConfig.gamma: float = 0.99`, valid in (0, 1].

- [ ] **Step 1: Write the failing tests** (with the `state(p1, p2)` helper of `tests/test_rl_margin_reward.py`)

```python
def test_margin_tanh_values():
    assert margin_tanh_reward(state(40, 40), "p1") == 0.0
    assert margin_tanh_reward(state(55, 40), "p1") == pytest.approx(math.tanh(1.0))
    assert margin_tanh_reward(state(40, 55), "p1") == pytest.approx(-math.tanh(1.0))
    assert -1.0 <= margin_tanh_reward(state(1000, 0), "p1") <= 1.0

def test_win_margin_values():
    assert win_margin_reward(state(40, 40), "p1") == 0.0          # a draw
    assert win_margin_reward(state(60, 40), "p1") == pytest.approx(0.5 + 0.5 * 20 / 40)
    assert win_margin_reward(state(40, 60), "p1") == pytest.approx(-0.75)
    assert win_margin_reward(state(1000, 0), "p1") == 1.0
    assert win_margin_reward(state(0, 1000), "p1") == -1.0

def test_rewards_table():   # replaces the existing one
    assert REWARDS == {"win_loss": reward, "margin": margin_reward,
                       "margin_tanh": margin_tanh_reward, "win_margin": win_margin_reward}
```

In `tests/test_experiment.py`: `test_gamma_defaults_to_0_99` (a ppo config without `gamma` loads
with 0.99, and `config_diff` with the same config plus `gamma` 0.99 is `[]`);
`test_gamma_bounds` (0.0 and 1.01 raise `ValueError`/`ValidationError`, 1.0 loads);
`test_new_reward_names_load` (`margin_tanh` and `win_margin` load, `"foo"` fails).

In `tests/test_rl_ppo_run.py`: `test_new_run_uses_config_gamma` (a tiny run with `gamma` 1.0 gives
`model.gamma == 1.0`); `test_resume_refuses_other_gamma` (resume of a tiny run folder with another
`gamma` raises `ResumeError` naming `gamma`). Follow the tiny-run pattern already in that file.

- [ ] **Step 2: Run them, expect FAIL** — `uv run --with pytest pytest tests/test_rl_margin_reward.py tests/test_experiment.py tests/test_rl_ppo_run.py -m "not slow"`: import error / missing field.
- [ ] **Step 3: Implement** the two reward functions (reuse the own/other computation of `margin_reward`), the literal, the `gamma` field with a bound check in `_check`, and `gamma=config.gamma` in the `MaskablePPO(...)` call of `ppo_run.py` (new run only; a resume loads the model, and the stored-config check refuses a gamma change).
- [ ] **Step 4: Run the full test command, expect PASS** — `uv run --with pytest pytest`; the count line shows no failures.
- [ ] **Step 5: Commit** — `git commit -m "Reward options margin_tanh and win_margin, gamma config field"`.

### Task 2: Screening 6 configs, decision rule, run script, runs

Blocked by Task 1.

**Files:**
- Create: `experiments/S12.json`, `S13.json`, `S14.json`, `S15.json` (copies of `S11.json`, `baseline` `S11`)
- Create: `scripts/run_s12_s15.sh` (pattern of `scripts/run_s9_s11.sh`, without the BC part)
- Modify: `experiments/README.md` (new section "## Screening 6: S12-S15" with run commands and "### Decision rule (written before the run)")
- Test: `tests/test_experiment_configs.py`

**Interfaces:**
- Consumes: `REWARDS` keys `win_loss`, `margin_tanh`, `win_margin`; `ExperimentConfig.gamma` (Task 1).
- Produces: run folders `data/experiments/S12/` to `S15/` with `seed0`-`seed3`, each with `eval.csv`, `final_eval.csv`, `ppo.csv`; log `data/experiments/run_s12_s15.log`.

| Arm | Change | `changes` text names |
|---|---|---|
| S12 | `"gamma": 1.0` | gamma 1.0 instead of SB3's 0.99 |
| S13 | `"reward": "win_loss"` | R0, plain win/loss from the B2 start |
| S14 | `"reward": "margin_tanh"` | R1, tanh(m/15) |
| S15 | `"reward": "win_margin"` | R2, 0.5 win + 0.5 margin/40 |

- [ ] **Step 1: Write the failing tests** — add to the expected-diff table in `tests/test_experiment_configs.py`: `"S12": ("S11", ["gamma"])`, `"S13": ("S11", ["reward"])`, `"S14": ("S11", ["reward"])`, `"S15": ("S11", ["reward"])`; add S12-S15 to `test_screening_3_configs_keep_the_step_budget` (or a new test asserting `steps == 962_560`, `checkpoint_every == 96_256`, `seeds == [0, 1, 2, 3]` for each).
- [ ] **Step 2: Run, expect FAIL** (files missing).
- [ ] **Step 3: Write the four configs.** Then run the tests, expect PASS.
- [ ] **Step 4: Write the decision rule** in `experiments/README.md`, as in the spec section "Decision rule": score as in screening 5 (S11 0.5585); paired difference and SE (sd of 4 per-seed differences / 2); decline check; R0 works = score above the 4-seed mean B2 greedy preset win rate (`data/experiments/B2/seed<k>/final_eval.csv`) and no decline; clearly better > 2 SE, clearly worse < -2 SE, else no detectable difference; gamma 1.0 goes into new configs unless S12 is clearly worse or declines; also reported: sampled win rate, `explained_variance`, gradient steps, per-seed scores. Write the B2 start level number into the rule, computed from the files, with the snippet.
- [ ] **Step 5: Write `scripts/run_s12_s15.sh`**: a trial of S12 with 4 seeds and 8,192 steps to a trial folder under `PPO_MEM_MAX` (default 6G), stop if the peak memory of the trial is above 85% of the cap; then S12, S13, S14, S15 one after another; `--resume` and `--skip-trial` as in `run_s9_s11.sh`; the log line per run with start, end, exit code, wall time, peak RSS, `memory.peak`.
- [ ] **Step 6: Commit configs, rule, script and tests before any full run** — `git commit -m "Screening 6 configs S12-S15, decision rule and run script"`.
- [ ] **Step 7: Run the trial, then the full runs.** Estimate from the 4-seed rate in `tests/test_experiment_configs.py::test_long_run_budget` (240.1 steps/s per training) plus S11's final evaluation (471 s): about 75 min per arm, about 5 h for all four. Expected: every arm exits 0 and has `done.json` and `final_eval.csv` for seeds 0-3.
- [ ] **Step 8: Full test command** `uv run --with pytest pytest` passes. `## Engineer: DONE` names the commit of step 6, the log lines, and the run folders.

### Task 3: Result record part 7 and the result line

Blocked by Task 2.

**Files:**
- Modify: `docs/analysis/2026-11-screening.md` (new "## Part 7: Screening 6 (S12-S15)" after part 6)
- Modify: `experiments/README.md` ("**Result (<date>):**" line under screening 6)

- [ ] **Step 1: Compute** the scores, per-seed scores, paired differences and SE, decline check, B2 start level, sampled win rates, `explained_variance` summary and gradient steps from the run folders, with one snippet that goes into part 7.
- [ ] **Step 2: Write part 7** in the form of part 6: commands, run data, final tables, scores, learning curves, PPO metrics, decision rule applied, sense check (`experiments/README.md`, "Sense check after a screening"), and per arm a written conclusion. R0's conclusion says whether win/loss works from the BC start and why, as far as known, with files and numbers. A result inside ±2 SE is written as "no detectable difference". The gamma conclusion says whether new configs write `gamma` 1.0.
- [ ] **Step 3: Write the Result line** in `experiments/README.md`, with the same numbers as part 7.
- [ ] **Step 4: Full test command passes; commit** — `git commit -m "Screening record part 7: S12-S15"`. `## Engineer: DONE` states the snippet output.

### Task 4: Learning section on the reward and gamma arms, and two explainer fixes

Blocked by Task 3.

**Files:**
- Modify: `docs/learn/l1-ppo-from-bc.md` (new section after section 4, "4b. What the reward and gamma arms showed") or Create: `docs/learn/reward-and-gamma-arms.md` (engineer's call; if a new doc, `l1-ppo-from-bc.md` links to it from section 4)

- [ ] **Step 1: Write the section**: the four arms and why each was chosen (from the spec and the session notes of `docs/learn/l1-ppo-from-bc.md`), what each showed (numbers from part 7 only), what is still open, and "Open questions for the session". Every claim is a fact with its file, or marked "Unsure" with what would settle it.
- [ ] **Step 2: Fix the two errors** the 2026-12-07 session found in `docs/learn/l1-ppo-from-bc.md`: section 9 says no sampled L1 win rates exist (they are in the local `final_eval.csv` files of `data/experiments/L1/seed<k>/`: give them, mean 0.504 sampled against 0.569 greedy over three presets and four seeds, checked against the files); section 7 and plateau explanation 1 say the B2 start "was meant to be flat" (state that B2's entropy after 10 epochs was 0.166 against B0's 0.164 in `bc.csv`, so it was not flatter in practice). Do not touch the "Session notes" section.
- [ ] **Step 3: Full test command passes; commit** — `git commit -m "Learning section on the reward and gamma arms; two L1 explainer fixes"`.
