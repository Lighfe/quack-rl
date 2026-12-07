# Wrap-up of the PPO screening line, and the roadmap after it

Date: 2026-11-29. Follows the stage review of #322 (PPO update size). Its three options were
overtaken by work the owner ran outside the loop (screening 4: S8; screening 5: S9-S11; the long
run L = S11, finished 2026-11-12). The owner chose none of them; this spec is a new intake.

## Intent

The PPO screening line (stages #296, #309, #322 and the owner's runs after them) has come to a
natural end: the long run L reached a plateau. This stage closes that line cleanly, explains to
the owner what the trained setup really is, gives the owner a tutoring tool, and cleans up the
backlog, so the next milestones start from a clear state.

The owner's wider aim, stated in this intake: the RL work should be educational for the owner.
The owner wants to understand each learning approach, its architecture, the theory and the
papers behind it, and why each important architecture or training decision was made and not
another. Explaining needs the owner in the loop; so does the analysis of why something worked or
failed. Earlier sessions where agents decided and explained on their own went badly.

## Goals

1. **L becomes L1**, and its result is recorded against the decision rule written before the run,
   with the usual sense check.
2. **The best L1 seed is playable as `agent:ppo`**; the four L1 agents carry L1 names.
3. **An explainer of L1** in `docs/learn/`: every important architecture and training decision,
   why it was taken and not another, the papers behind it, and what research setups do
   differently. It is written to be gone through with the owner, not as a finished verdict.
4. **A tutor skill** that the owner starts in a main session to go through an explainer doc
   interactively.
5. **A project rule for learning work** in `AGENTS.md`.
6. **Backlog clean-up**: the doc fixes that are still valid, one small tournament check, and
   written reports of the kit problems for the owner to file with agent-graph-kit.

## Non-goals

- New training runs. L1 is recorded from its run folders as they are.
- Any work of the two milestones below beyond writing them down.
- Frontend work. The frontend issues stay parked (owner decision).
- Edits to the copied kit files (`docs/process.md`, `docs/team/*`): kit problems are written up
  for upstream, not fixed locally.
- Rewriting the parked RL issues. That happens when the Educational RL milestone is designed.

## Facts this stage starts from

L (`experiments/L.json`): S11 (MaskablePPO, actor from BC model B2, critic warm-up 51,200 steps,
`target_kl` 0.03, reward `margin`, opponents the three preset bots, seeds 0-3) with 4,235,264
steps and `checkpoint_every` 192,512. The run log `data/experiments/run_long.log`: exit 0, wall
5:02:57, L equals S11 up to 962,560 for every seed, agents saved as
`data/agents/long-s11-seed<k>`.

The planner's own reading of the run folders on 2026-11-29 (to be recomputed and checked by the
engineer, not copied):

| | seed 0 | seed 1 | seed 2 | seed 3 | mean |
|---|---|---|---|---|---|
| final score (greedy, 3 presets, `final_eval.csv`) | 0.395 | 0.712 | 0.538 | 0.633 | 0.569 |
| preset win rate at 962,560 (`eval.csv`) | 0.503 | 0.507 | 0.600 | 0.577 | |
| preset win rate at 4,235,264 (`eval.csv`) | 0.393 | 0.570 | 0.570 | 0.697 | |

S11's score is 0.5585. By the decision rule ("Decision rule for L" in `experiments/README.md`):
the mean is higher, but only 2 of 4 seeds are not lower at the last checkpoint, so "L helps"
fails. The preset curve at its last three checkpoints is 0.503, 0.578, 0.558 against 0.547 at
962,560, so the decline rule does not trigger. The curve rises to about 0.58 by 600k steps and
stays between 0.48 and 0.58 after that: a plateau after learning.

The L1 setup (`src/quack_rl/rl/ppo_run.py`): MaskablePPO `MlpPolicy`, separate actor and critic
MLPs of two 256-unit ReLU layers each (1,529 inputs, 88 actions, about 1M weights in total), SB3
defaults otherwise (learning rate 3e-4 constant, gamma 0.99, GAE lambda 0.95, clip 0.2, entropy
coefficient 0, `n_epochs` 10 cut by `target_kl`, advantage normalization, orthogonal init, gradient
clipping 0.5). No observation normalization, reward scaling, learning-rate schedule, layer norm or
history encoder. The `margin` reward (`src/quack_rl/rl/reward.py`) is given only at the end of
a game: the point difference, scaled and clipped to [-1, 1].

Correction found in the stage review of #322: the logged `approx_kl` of sb3_contrib is the mean
over the minibatches of the last pass that ran, not over the whole update.
`docs/specs/2026-11-11-ppo-update-size.md` (lines 14 and 144) still says the latter.

## Requirements

### R1. L1 record

- `experiments/L.json` becomes `experiments/L1.json` with `"id": "L1"`; every tracked reference
  to L as an experiment (README, tests, `scripts/run_long.sh`, `scripts/save_run_agent.py`
  docstring) names L1. Historic text that records what happened (the run log, commit messages)
  stays as it is.
- The run folder `data/experiments/L/` becomes `data/experiments/L1/`, and the `id` in each
  seed's `config.json` becomes `L1`, so `run_experiment.py --config experiments/L1.json --resume`
  would accept the folder. `data/` is git-ignored; the README says the rename was done on
  2026-11-29 and that `run_long.log` still names L.
- The result goes into `experiments/README.md` (after "Decision rule for L", as the earlier
  "**Result**" lines) and into the screening record `docs/analysis/2026-11-screening.md` as part 6
  "Long run L1", in the form of the earlier parts: run data, final table, scores against S11,
  learning curve, the decision rule applied, the sense check of `experiments/README.md`.
- The agents: `data/agents/long-s11-seed<k>/` are replaced by `data/agents/l1-seed<k>/`, and
  `data/agents/ppo/` is added from the seed with the highest final score (seed 1 by the table
  above, unless the engineer's recomputation differs), all saved with `scripts/save_run_agent.py`
  from the renamed run folders. `agent:ppo-online` keeps its name. The run script's default
  `AGENT_PREFIX` becomes `l1`.
- `docs/specs/2026-11-11-ppo-update-size.md` gets a one-line correction note at lines 14 and
  144 that points to part 4 of the screening record (the approx_kl fact above). The rest of that
  spec stays as recorded.

### R2. L1 explainer

`docs/learn/l1-ppo-from-bc.md`. For each decision of the L1 setup: what it is, what it does in
our run (pointing to the code and, where it helps, to the run data), why it was chosen and what
the main alternatives are, the paper behind it, and what common research setups do instead. At
least: the PPO objective (clipped surrogate, value loss, entropy term) and why PPO and not
another algorithm; invalid-action masking; GAE and gamma with a reward only at the game end;
the `margin` reward; the network (separate actor and critic, size, ReLU, init) and the
observation layout as input; the update settings (`n_steps`, `batch_size`, `n_epochs`,
`target_kl`); BC initialization and the critic warm-up; training against a fixed mix of rule
bots (not self-play); greedy and sampled evaluation and the decision rules. It ends with a
section on what research setups add that L1 does not have, and with open questions for the
tutoring session.

Rules: facts about our code are checked against the code and name the file. Paper references
name authors, year and title; no reference is given that the writer has not checked. Where the
writer is unsure, the text says so. The doc names no conclusion as settled that only the owner
can draw. It reads well without the tutor skill.

### R3. Tutor skill and the learning rule

- A project skill `rl-tutor` (`.agents/skills/rl-tutor/SKILL.md`, symlink
  `.claude/skills/rl-tutor` -> `../../.agents/skills/rl-tutor`), started by the owner in a main
  session with a doc path or topic. It goes through an explainer doc with the owner section by
  section: it explains, asks the owner questions to check understanding, answers from the repo's
  code and run data (naming files), separates fact from guess, and at the end writes the owner's
  open questions and conclusions into a "Session notes" section of the doc, only with the
  owner's agreement. It starts no training run and edits no file other than that doc.
- `AGENTS.md` gets a section "Learning work": a stage that adds or tests an RL method includes
  a learning task (an explainer in `docs/learn/`, gone through with the owner via `rl-tutor`); a
  method that misses its bar gets a written conclusion of why (fails here, or does not fit this
  game, and the evidence), not a "we have it"; the stage review of such a stage adds a short
  "What we learned" paragraph to its purpose check. `AGENTS.md` also lists the skill under
  "Skills and subagents".

### R4. Backlog clean-up

- #278 (quack_rule_changes: one policy-stack paragraph, no archive history), widened by the
  items of #299 (three more recipe files) and by the sentence the stage review of #322 asked for:
  saved agents record their observation layout, and `src/quack_rl/rl/agents.py` refuses an
  agent made for another layout, so a new layout retires every saved agent. The owner closes
  #299 as merged.
- #226 (marimo-notebook skill), decided: keep it, since `notebooks/rl_monitor.py` is a live
  marimo notebook. Rewrite the bold "Important" at `SKILL.md:246` with its reason, and give the
  `description` trigger conditions (the content of #177). The owner closes #177 as merged.
- #279 (AGENTS.md: say what the memory cap is), as it stands.
- #49 (tournament verify sample also checks `seats.parquet`), as it stands.
- Kit reports: one Markdown report per kit problem in `docs/kit-reports/`, for the owner to file
  in agent-graph-kit: #300, #280, #315, #316, #227, and the two `docs/team/qa-engineer.md`
  findings of the stage review of #322 (the browser check's two dev-server steps; "Do not install
  anything" against `uv run --with pytest`). Each report: the kit file and line, the problem, the
  evidence (issue and commit links), the proposed fix, and whether it still applies after kit
  0.2.2. The issues stay parked.

## Coverage

| Requirement | Covered by |
|---|---|
| R1 L1 record | task "L1 record" |
| R2 L1 explainer | task "L1 explainer" |
| R3 tutor skill and learning rule | task "Tutor skill and learning rule" |
| R4 rule-skill text | #278 |
| R4 marimo skill | #226 |
| R4 memory cap note | #279 |
| R4 tournament verify | #49 |
| R4 kit reports | task "Kit reports" |
| Roadmap | this spec, not a task |

## Triage of the open issues (owner decisions, 2026-11-29)

- Closed by the owner, with comments: #317, #307, #323, #306, #163, #324, #86, #305. After this
  spec: #299 and #177 as merged into #278 and #226.
- In this stage: #278, #226, #279, #49, and the kit reports for #300, #280, #315, #316, #227.
- Parked for the Educational RL milestone: #302, #301, #297, #303, #304, #57, #84, #175, #298,
  #308. That milestone rewrites them when it is designed.
- Parked, frontend (owner: no frontend work planned now): #281, #282, #224, #255, #241, #268.
- Parked, tournament: #283, #284.
- Parked, kit (after their reports): #300, #280, #315, #316, #227.

## Roadmap after this stage

Two milestones, each designed with the owner in its own `/stage-start`. Neither is set in stone.

### Milestone - Educational RL

A broad tour of RL method families on this game, each with a proof that it works or a written
conclusion of why it does not. The owner learns each method: idea, architecture, theory, papers,
and why each important decision was made and not another. The owner is in the loop for the
explaining and for the analysis of results. If one method looks promising, it may get a long run
of its own to see how far it gets.

Candidate topics (order and form decided when the milestone is designed):

- Value-based off-policy learning (DQN family), as a contrast to PPO.
- Offline RL from recorded games (BC, CQL, IQL), with more varied data (#303, #304, #283).
- Self-play and game-theoretic methods for two players (fictitious play, NFSP and kin).
- Model-based RL: search with a learned part (#301, #297).
- Reward design (#57, #84) and observation encodings (#175).
- Strategy-level exploration (added 2026-12-07, from the tutor session on
  `docs/learn/l1-ppo-from-bc.md`). PPO samples each decision on its own, so in the shop it
  tries mixtures ("60% red, 40% green") and hardly ever a committed strategy ("always red").
  If strategies pay off only when committed, the gradient may never point to any of them. Three
  ideas the owner likes: a strategy-conditioned policy (a strategy variable drawn once per game
  and fed to the policy, as AlphaStar conditioned on a build-order statistic z); parameter-space
  noise (weights perturbed once per game, Plappert et al. 2018); a population or league of
  agents pushed toward different strategies (AlphaStar's league, PSRO). Related: the explosion
  choice is one deterministic rule in every rule bot, so BC copied it with no spread and PPO
  rarely tries the other option. First measurement: per-phase entropy (#334).
- Interpretability: what a model learned, as strategy and insight. Start from the literature
  (explainable RL surveys; concept probing as in the AlphaZero chess work; policy distillation
  into readable rules; feature attribution), not from a fixed list of things to look for (#302).
  Two angles the owner named: counterfactual probe states (real shop states from recorded games
  with one thing changed, such as money or being behind, and the sampled action distribution
  over n >= 10 samples), and how an agent differs from other agents and from its own earlier
  checkpoints. The dream: findings such as "it plays more risky when behind" or "it buys red and
  orange for their synergy".
- A results report that concludes the PPO screening line (#298) and a monitor view of several
  experiments (#308), when they help a topic above.

### Milestone - Transfer Learning

Two rulesets that differ in one specific rule, and a test of how an agent trained on one does on
the other (as is, and with further training). This changes two current rules of the project: v2.3
is the only ruleset (older ones are archived), and an agent refuses to load for another
observation layout. The milestone decides how two rulesets live side by side and whether the rule
change keeps the observation layout. It comes after Educational RL, so it can build on a good
base agent.
