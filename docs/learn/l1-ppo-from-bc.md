# L1: PPO from a BC start, decision by decision

This doc explains the training setup of the long run L1 (`experiments/L1.json`): every important
decision of its architecture and training, what it does in our run, why it was taken and not
another option, the paper behind it, and what common research setups do instead. It prepares a
tutoring session with the owner. It does not settle conclusions: where the doc gives a reading of
the data, it is a reading to discuss, not a verdict.

How to read it:

- Each decision section has the same parts: **What it is**, **In our code**, **What it does in
  our run**, **Alternatives and why this one**, **What research setups do**.
- Every number about the L1 run comes from committed files: `experiments/L1.json`,
  `experiments/README.md` ("Decision rule for L1" and its result), part 6 of
  `docs/analysis/2026-11-screening.md` (in this doc: "part 6"), and
  `docs/evidence/326-l1-data.md`. The run folders under `data/` are not in git.
- Settings that L1 does not set come from the installed library versions: stable-baselines3
  2.9.0 and sb3-contrib 2.9.0 (read from the installed code, not from memory).
- Each point the writer is unsure of is marked with the word "Unsure:" in the text.
- References are listed at the end as [R1], [R2], ... .

## The setup at a glance

| item | L1 value | where it is set |
|---|---|---|
| algorithm | MaskablePPO, `MlpPolicy` | `run_ppo_seed` in `src/quack_rl/rl/ppo_run.py` |
| actor network | 1,529 inputs, two hidden layers of 256 ReLU units, 88 outputs | `policy_kwargs` in `ppo_run.py`, `hidden` 256 in `L1.json` |
| critic network | separate, same shape, 1 output | `policy_kwargs` (`net_arch=dict(pi=[256, 256], vf=[256, 256])`) |
| weights | 937,817 in all: actor 480,088, critic 457,729 | counted from the built model (see "The network") |
| actor start | BC model B2 of the same seed | `init_from_bc` in `L1.json`, `load_bc_into_actor` in `ppo_run.py` |
| critic warm-up | actor frozen for the first 51,200 steps (50 updates) | `critic_warmup_steps` in `L1.json`, `_make_callback` in `ppo_run.py` |
| reward | `margin`: (own points - opponent points) / 40, clipped to [-1, 1], only at the game end | `margin_reward` in `src/quack_rl/rl/reward.py` |
| opponents | uniform mix of the three preset rule bots, one drawn per game | `opponents` in `L1.json`, `OpponentMix` in `src/quack_rl/rl/opponents.py` |
| seat | p1 or p2, drawn per game | `seat="random"` in `run_ppo_seed` |
| rollout | `n_steps` 1,024 decisions, one env | `L1.json` |
| minibatch | `batch_size` 64, so 16 minibatches per pass | `L1.json` |
| passes per update | at most 10 (`n_epochs`, SB3 default), cut short by `target_kl` 0.03 | `L1.json`; default in sb3-contrib |
| learning rate | 3e-4, constant | SB3 default |
| gamma, GAE lambda | 0.99, 0.95 | SB3 default |
| clip range | 0.2 (no value clipping) | SB3 default |
| loss weights | value coefficient 0.5, entropy coefficient 0.0 | SB3 default |
| other | advantage normalization per minibatch, gradient norm clipped at 0.5, Adam with eps 1e-5, orthogonal init | SB3 defaults |
| budget | 4,235,264 steps per seed (4,136 updates), seeds 0-3 | `L1.json` |
| result | score 0.5694 against S11's 0.5585; "L1 helps" fails by the rule | `experiments/README.md`, part 6 |

A "step" here is one decision of the agent. `QuackEnv` (`src/quack_rl/rl/single_env.py`) skips
the moments where the agent can only `Wait`, and the opponent bot acts inside `step`, so the agent
only sees real decisions. A game has about 108 of them: part 6 logs about 9.1 to 9.4 finished
games per rollout of 1,024 steps (`games` column), and 1,024 / 9.44 is about 108.

---

## 1. The PPO objective, and why PPO

### What it is

PPO (Proximal Policy Optimization, Schulman et al. 2017 [R1]) is an actor-critic policy gradient
method. The **actor** (the policy) gives a probability for each action; the **critic** (the
value function) estimates how good a state is. PPO collects a batch of experience with the
current policy, then does several passes of minibatch gradient steps on it. The loss of one
minibatch has three terms:

1. **Clipped surrogate (policy) loss.** For each step, the ratio r = pi_new(a|s) / pi_old(a|s)
   says how much more (or less) likely the new policy makes the action that was taken. It is
   multiplied by the advantage A (how much better the action was than expected). PPO takes the
   minimum of r * A and clip(r, 1 - 0.2, 1 + 0.2) * A. So once the policy has moved an action's
   probability by more than 20% in the helpful direction, that step gives no further push. This
   is a cheap stand-in for the trust region of TRPO [R2]: it lets PPO reuse the same data for
   several passes without the policy running away from the data it was collected with.
2. **Value loss.** The mean squared error between the critic's value and the return target,
   weighted by 0.5.
3. **Entropy term.** Minus the entropy of the policy, times a coefficient. A positive
   coefficient rewards the policy for staying uncertain, which keeps it exploring. The idea is
   from A3C [R3] and is in the PPO paper's combined loss [R1].

### In our code

- `run_ppo_seed` in `src/quack_rl/rl/ppo_run.py` builds
  `MaskablePPO("MlpPolicy", env, n_steps=..., batch_size=..., target_kl=..., seed=seed,
  device="cpu", policy_kwargs=policy_kwargs(config.hidden))`. No other algorithm setting is
  passed, so the rest are the defaults of sb3-contrib 2.9.0.
- The loss is in `MaskablePPO.train` (`sb3_contrib/ppo_mask/ppo_mask.py`):
  `loss = policy_loss + self.ent_coef * entropy_loss + self.vf_coef * value_loss`, with
  `clip_range` 0.2, `vf_coef` 0.5, `ent_coef` 0.0, and the advantages normalized per minibatch
  (`normalize_advantage=True`). Value clipping is off (`clip_range_vf=None`).

### What it does in our run

- The entropy coefficient is 0, so nothing in the PPO loss holds the policy's uncertainty up. In
  part 6 the logged entropy falls from 0.1132 (first fifth of the run) to 0.0781 (last fifth),
  in nats, averaged over decisions. For comparison, a uniform choice among all 88 actions would
  be ln 88 = 4.48 nats; most decisions have far fewer legal actions, so the true maximum per
  decision is lower. An entropy of about 0.1 means the policy is close to deterministic at most
  decisions.
- The actor and the critic sit in one optimizer and one loss. With separate networks (section 5)
  the value loss does not change the actor's weights, but the gradient clipping at 0.5 is on the
  norm of all parameters together, so a large value gradient shrinks the actor's step in the same
  minibatch. Unsure: whether this matters in our run; no logged number shows the gradient norms.

### Alternatives and why this one

- The repo does not record why PPO was chosen. The spec `docs/specs/2026-11-05-rule-bots-and-rl-proof.md`
  names "MaskablePPO against the new bots" and gives no reason. Unsure: the likely reasons are
  the usual ones below, not a recorded decision.
- **Why PPO is a common first choice:** it works with discrete actions, it is stable with the
  default settings across many tasks, it has few settings, and sb3-contrib ships a version with
  action masking (`MaskablePPO`, see section 2) on top of a maintained library [R4].
- **A2C / A3C** [R3]: the same actor-critic idea, but one gradient step per batch. PPO reuses
  each batch for several passes, so it needs fewer games for the same progress.
- **TRPO** [R2]: a real trust region (a hard limit on the KL divergence between old and new
  policy), solved with second-order maths. PPO's clipping is a simpler approximation. Engstrom et
  al. [R5] show that much of PPO's edge over TRPO in practice comes from code-level details, not
  from the clipping itself.
- **DQN family** [R6]: learns action values off-policy from a replay buffer, so old games can be
  reused many times. Masking is easy (take the max only over legal actions; the repo's CQL does
  this, `train_cql` in `src/quack_rl/rl/offline.py`). It is the main contrast to PPO and a
  candidate topic of the Educational RL milestone.
- **Search with a model** (AlphaGo-style [R7]): needs a model of the game. The repo has a
  planner seat (`src/quack_rl/rl/planner.py`); search is a separate topic.

### What research setups do

PPO is the default on-policy method in many game setups: OpenAI Five trained Dota 2 with PPO at a
very large scale [R8], and MAPPO [R9] reports that PPO is a strong baseline in cooperative
multi-agent games. Research setups usually keep the clipped objective and tune the settings in
section 6. In discrete-action games an entropy bonus is common: the PPO paper's Atari setting uses
an entropy coefficient of 0.01 [R1, Table 5]; its continuous-control setting uses none [R1,
section 6.1].

---

## 2. Invalid-action masking

### What it is

In most game states only a few of the 88 actions are legal. Masking sets the logit of every
illegal action to a huge negative number before the softmax, so the policy gives those actions
probability 0, samples only legal ones, and the gradient flows only through legal actions. Huang
and Ontañón [R10] show that this still gives a valid policy gradient and that it matters more as
the share of invalid actions grows.

### In our code

- `action_mask` in `src/quack_rl/rl/encode.py` gives a 0/1 vector over the 88 actions from the
  engine's `legal_actions`. `QuackEnv.action_masks` in `src/quack_rl/rl/single_env.py` hands it
  to MaskablePPO.
- sb3-contrib replaces the masked logits with -1e8 (`apply_masking` in
  `sb3_contrib/common/maskable/distributions.py`).
- The mask is also stored in the rollout buffer and used again in the update
  (`evaluate_actions(..., action_masks=rollout_data.action_masks)` in `ppo_mask.py`), so the
  probabilities in the ratio r are the masked ones.
- The BC model uses the same idea: `masked` in `src/quack_rl/rl/offline.py` fills illegal
  logits with -1e9 before the cross entropy.
- At play time, `PolicyBot.choose` in `src/quack_rl/rl/policy_bot.py` passes the mask too, so
  an agent never plays an illegal move.

### What it does in our run

The agent never wastes a step on an illegal action, and the logged entropy (section 1) is the
entropy over the legal actions only. If the env got an illegal action anyway, it would play the
first legal one and flag it in `info["illegal_action"]` (`single_env.py` docstring); with the
mask passed this does not happen.

### Alternatives and why this one

- **No mask, penalty for illegal moves:** the agent must first learn the rules, and most early
  steps are wasted. [R10] shows this scales badly as the action space grows.
- **No mask, replace an illegal move silently:** the agent gets credit for a move it did not
  choose, which confuses learning.
- **A smaller action space per phase:** possible, but the masked flat action space keeps one
  network output for all phases.

### What research setups do

Masking is the standard in strategy games with rules; the "37 implementation details" post [R11]
lists it as a detail used in AlphaStar and OpenAI Five.

---

## 3. GAE and gamma, with a reward only at the game end

### What it is

The policy gradient needs an advantage for each step: was this action better or worse than the
critic expected? GAE (Generalized Advantage Estimation, Schulman et al. 2015 [R12]) mixes
one-step and many-step estimates:

- delta_t = r_t + gamma * V(s_{t+1}) - V(s_t) (one-step surprise)
- A_t = delta_t + (gamma * lambda) * delta_{t+1} + (gamma * lambda)^2 * delta_{t+2} + ...

lambda = 0 trusts the critic fully (low variance, biased if the critic is wrong); lambda = 1
uses the whole remaining game (unbiased, high variance). Gamma discounts later rewards. The GAE
paper treats gamma itself as a bias-variance knob of the estimator, not only as part of the task
[R12, section 2].

### In our code

- gamma 0.99 and `gae_lambda` 0.95 are SB3 defaults (not set in `L1.json`).
  `RolloutBuffer.compute_returns_and_advantage` in `stable_baselines3/common/buffers.py` runs the
  recursion above backwards over the rollout and sets the value target to
  `returns = advantages + values` (a TD(lambda) return).
- The reward is paid only when the game ends: `_step_seat` in
  `src/quack_rl/rl/parallel_env.py` returns `reward_fn(...)` if the game is done and `0.0`
  otherwise. Every other step has reward 0.

### What it does in our run

- With about 108 decisions per game, two different weights of the end reward matter for the
  first decision of a game, and they must not be mixed up:
  - **Discounted return** (what the value of a state means with gamma 0.99): the end reward
    counts with weight 0.99^108, about 0.34. This is what a perfect critic would predict for an
    early state, so the discount alone shrinks an early state's value to about a third of the
    final margin.
  - **The target SB3 trains on** (the TD(lambda) return of
    `RolloutBuffer.compute_returns_and_advantage`): the end reward enters an early step's target
    directly only with weight (gamma * lambda)^108 = (0.99 * 0.95)^108, about 0.0013. The rest
    of that target is made of the critic's own predictions for the later states of the game
    (each later step adds a share (1 - lambda) of its value estimate). So early in a game the
    target is almost all the critic's own guess; the end reward reaches the first decisions
    mainly by being passed back through the critic over many updates, not directly.
  - Late decisions get both a larger direct weight and a less discounted value, so they get
    sharper credit than early ones.
- All the learning signal of a game is one number at its end. Each rollout of 1,024 steps holds
  about 9.1 to 9.4 game ends (part 6, `games`). Every advantage in the rollout is built from those few
  numbers plus the critic's guesses. This makes the critic important: part 6 logs an
  `explained_variance` (how much of the return's variance the critic explains) of about 0.71 to
  0.75.
- Unsure: with gamma below 1 and a reward only at the end, a won game with more decisions is
  worth a bit less than a won game with fewer, and a lost game with more decisions costs a bit
  less. In this game the number of decisions depends on choices (for example how many chips are
  drawn), so the discount may push the policy slightly in the draw-or-stop choice. Whether this
  is large enough to matter has not been measured.

### Alternatives and why this one

- **gamma = 1** (no discount): fits a game that always ends, and the repo's CQL uses it
  (`train_cql` docstring in `offline.py`, "`gamma = 1`"). With PPO it gives higher-variance
  advantages early in the game.
- **lambda = 1** (Monte Carlo returns): no reliance on the critic, more variance.
- The SB3 defaults were kept; the repo records no tuning of gamma or lambda. They equal the
  values of the PPO paper's continuous-control table [R1, Table 3].

### What research setups do

Andrychowicz et al. [R13] (a large study of on-policy settings, in continuous control) call gamma
"one of the most important hyperparameters" and say it should be tuned per environment, starting
at 0.99; they recommend lambda = 0.9. Board-game work often uses no discount with a win/loss
reward at the end (AlphaGo's policy gradient stage [R7]).

---

## 4. The `margin` reward

### What it is

The reward at the game end is the point difference, scaled and clipped:
(own points - opponent points) / 40, clipped to [-1, 1].

### In our code

- `margin_reward` in `src/quack_rl/rl/reward.py`; `MARGIN_SCALE = 40.0`.
- The docstring of `MARGIN_SCALE` records why 40: in 800 games among the three preset bots and
  `bot:random`, the absolute margin had its 95th percentile at 39 points. So almost every margin
  stays inside (-1, 1) and is not clipped.
- `REWARDS` maps `"margin"` to it; `L1.json` sets `"reward": "margin"`.

### What it does in our run

- A close loss and a heavy loss are no longer the same: the reward tells the agent "by how much".
  In part 6 the logged `mean_reward` (mean end reward of the games of a rollout) stays between
  -0.0484 and -0.0029 per fifth of the run: in training games the agent ends roughly 0.1 to 1.9
  points behind on average (multiply by 40; exact only if no margin was clipped), while it wins more than half of its greedy
  evaluation games (section 9). Unsure: training plays sampled actions and evaluation plays greedy
  ones, so the two numbers are not of the same policy; see section 9.
- The agent is paid for margin, but judged by win rate. These can pull apart: a policy can raise
  its mean margin by winning big sometimes while losing more often.

### Alternatives and why this one

- **Win/loss** (+1, 0, -1; `reward` in `reward.py`): the baseline S0. Screening 1 compared the
  two, with everything else equal: S0 (win/loss) scored 0.0036 and S2 (margin) 0.0181, and S2
  was chosen (part 1 of the screening record). All of screening 1 was near the floor, so that
  comparison was made on very weak policies.
- **Shaped rewards during the game** (for example for points gained in a round): more signal per
  step, but a shaped reward can teach behaviour that scores the shaping, not the game. Not tried
  in the repo; issues #57 and #84 are parked for the Educational RL milestone.
- **Margin without clipping, or another scale:** not tried.

### What research setups do

Two-player board-game work usually pays only win/loss at the end (AlphaGo [R7]). Large game
setups add shaped rewards: OpenAI Five used a shaped reward and notes that it likely shaped the
agent's play style [R8]. Many PPO setups also scale rewards by a running estimate of the return's
spread (reward scaling, [R5], [R11]); L1 does not (see "What research setups add").

---

## 5. The network, its initialization, and the observation as its input

### What it is

Two separate multilayer perceptrons (MLPs): the actor maps the observation to 88 logits, the
critic maps it to one value. Each has two hidden layers of 256 units with ReLU.

### In our code

- `policy_kwargs` in `src/quack_rl/rl/ppo_run.py`:
  `net_arch=dict(pi=[hidden, hidden], vf=[hidden, hidden])`, `activation_fn=torch.nn.ReLU`,
  with `hidden` 256 from `L1.json`. The dict form gives the actor and the critic their own layers;
  the shared "features extractor" before them is only a flatten step with no weights.
- The built model (sb3-contrib 2.9.0): `policy_net` Linear(1529, 256), ReLU, Linear(256, 256),
  ReLU, then `action_net` Linear(256, 88); `value_net` the same shape with `value_net`
  Linear(256, 1). Weights: actor 480,088, critic 457,729, total 937,817.
- **Initialization.** SB3's `ActorCriticPolicy` uses orthogonal initialization (`ortho_init=True`)
  with gain sqrt(2) for the hidden layers, 0.01 for the action layer and 1 for the value layer
  (`stable_baselines3/common/policies.py`). In L1 this holds only for the critic: the actor's
  three layers are then overwritten by the BC weights (section 7). The BC network
  (`make_mlp` in `src/quack_rl/rl/offline.py`) started from PyTorch's default init for `Linear`.
- **Why 256 and ReLU.** `docs/specs/2026-11-07-rl-experiment-setup.md` ("Shared network") says
  so: the BC model was already a 256x256 ReLU MLP, and PPO can only load BC weights into an actor
  of the same shape. The SB3 default would have been 64x64 with Tanh (`activation_fn` default
  `Tanh` in `ActorCriticPolicy`).

### The observation layout (the network's input)

- `vectorize` and `vector_names` in `src/quack_rl/rl/encode.py`, layout 10 (`BOARD_LAYOUT`), give
  1,529 floats. By name prefix: `map` 1,080 (54 fields x 2 seats x 10 channels: 8 colour flags,
  chip value, placement order), `own` 160 and `opponent` 118 (status, chip colours, scalars, bag
  counts, derived features, the own hand), `board` 50 (point board), `ahead` 33 (look-ahead
  window of 11 fields x 3), `shop` 32, `card` 20, `deck` 20, `phase` 9, and 7 single entries
  (`round`, `rounds`, `explosion_limit`, `field_gap`, `points_gap`, `last_round`,
  `restart.available`).
- The view holds only what the seat may know: no draw order, and the opponent's hidden hand
  counts as in the opponent's bag (`observe` in `encode.py`).
- The values are raw: counts, points, money, placement order. There is no normalization.
  `observation_bounds` in `encode.py` gives 197 of the 1,529 entries no upper bound (`inf`).
- The vector is flat: the MLP sees the 54-field map as 1,080 unrelated numbers, with no notion
  that field 12 is next to field 13. There is no memory of earlier steps (no recurrent layer);
  the design spec argues that against a fixed, memoryless bot the seat's view is Markov
  (`docs/specs/2026-10-08-quack-rl-design.md`, line 131).

### What it does in our run

- 1,080 of the 1,529 inputs (71%) are the map block. Unsure: how much of the network's capacity
  goes into the map, and whether the summary features (`derived` in `src/quack_rl/rl/derive.py`,
  for example `explosion_chance`, `points_gap`) carry most of the decision. No probe of this
  exists yet.
- Unnormalized inputs of very different sizes (flags of 0/1 next to points that grow during the
  game) can make some inputs dominate the first layer's sums. Unsure: whether this hurts here;
  the BC model learned from the same raw inputs and reached about 0.46 against the presets (B2
  start level, from "+0.100" in the screening 5 result of `experiments/README.md`; part 6 gives
  0.5585 for S11).

### Alternatives and why this one

- **Shared trunk** for actor and critic (one body, two heads): fewer weights and shared
  features, but the two losses can interfere. Phasic Policy Gradient [R14] describes this
  trade-off and proposes a way to get both.
- **Other sizes or Tanh:** bound by the BC shape (above).
- **Structured inputs** (a 1-D convolution over the 54 fields, or attention over chips): would
  use the board's order. Issue #175 (observation encodings) is parked.

### What research setups do

- Andrychowicz et al. [R13] (continuous control) found separate policy and value networks better
  in four of five environments, two hidden layers to work well, Tanh better than ReLU in their
  tasks, wider value networks to be harmless, and recommend a last policy layer with 100x smaller
  initial weights, which is close to what SB3's gain of 0.01 (against sqrt(2) for the hidden
  layers) does. Our actor's last layer comes from BC
  instead and is not small.
- The orthogonal init with these gains goes back to OpenAI Baselines [R11]; orthogonal init
  itself is analysed by Saxe et al. [R15].
- Game setups with structure use structured encoders: OpenAI Five feeds processed observations
  into a 4,096-unit LSTM [R8]; AlphaStar uses transformers and recurrent cores [R16].

---

## 6. The update settings: `n_steps`, `batch_size`, `n_epochs`, `target_kl`

### What it is

One PPO update: collect `n_steps` decisions with the current policy (a rollout), compute the
advantages, then do up to `n_epochs` passes over the rollout in shuffled minibatches of
`batch_size`. `target_kl` stops the update early when the policy has moved too far from the
rollout's policy.

### In our code

- `L1.json`: `n_steps` 1,024, `batch_size` 64, `target_kl` 0.03; `n_epochs` is not set, so it is
  the default 10.
- One env (`run_ppo_seed` builds one `_RecordingEnv`), so a rollout is 1,024 decisions, about
  9.4 games.
- 1,024 / 64 = 16 minibatches per pass, at most 160 gradient steps per update.
- The early stop in `MaskablePPO.train`: before each minibatch step it computes an approximate KL
  between old and new policy on that minibatch, `mean((exp(log_ratio) - 1) - log_ratio)`, and
  breaks out of the update if it is above `1.5 * target_kl`, here 0.045. The minibatch that
  crosses the limit is not applied.
- The logged `approx_kl` in `ppo.csv` is the mean over the minibatches of the last pass that ran,
  not over the whole update (part 4 of the screening record, "Correction to that note").
  `epochs_run` counts the passes of each update, the cut one included (`_make_callback`
  docstring).

### What it does in our run

- Part 6: `epochs_run` is about 2.9 to 3.3 per update in every fifth of the run, `approx_kl`
  0.0223 to 0.0233, `clip_fraction` 0.036 to 0.043. So a typical update makes about 3 passes
  (about 48 gradient steps) and then stops.
- The budget is 4,136 updates per seed (4,235,264 / 1,024).

### Alternatives and why this one

These settings came out of the screenings, one change at a time (`experiments/README.md` and
the screening record):

- **The SB3 defaults without early stop** (S0-S5): `approx_kl` was 0.05 to 0.16 in every window
  that trained the actor (part 3), far above the common 0.01 to 0.02. With a BC start (S3-S5) the
  greedy preset curve fell from 0.19-0.29 at the first checkpoint to 0.02-0.04 at the last.
- **Larger rollouts** (S6: `n_steps` 4,096, `batch_size` 256): roughly halved the KL but was not
  enough on its own (`experiments/README.md`, "Screening 4: S8").
- **Early stop** (S7: `target_kl` 0.03 on S1): score 0.1714 against S1's 0.0011, the first clear
  step up (part 4 and `experiments/README.md`, "Screening 4: S8").
- **Early stop plus a larger rollout** (S8: `n_steps` 2,048, `batch_size` 128): not better than
  S7 (0.1464 against 0.1714), so it was dropped.
- With the early stop, the BC starts no longer collapsed (screening 5: S9-S11 beat S3-S5 at 10 of
  10 checkpoints), and S11 became L1's base.
- Caveat recorded in `experiments/README.md` (screening 5 result): the early stop also cut the
  gradient steps to about 50,000 per seed against 150,400 for S3-S5, so "smaller updates" and
  "less training" were not separated.

### What research setups do

- The PPO paper's settings [R1]: for continuous control a horizon of 2,048, 10 epochs,
  minibatch 64 (the SB3 defaults); for Atari 8 parallel actors with a horizon of 128, 3 epochs,
  and a learning rate and clip range that decay to 0.
- Most setups run many environments in parallel, so one update sees many more games than our
  9.4. OpenAI Five used batches of about 2 million frames [R8].
- KL early stopping is one of the optional details in [R11], with `target_kl` 0.01 there; it is
  an alternative to tuning `n_epochs`.

---

## 7. BC initialization and the critic warm-up

### What it is

Instead of starting PPO from random weights, the actor starts from a behaviour cloning (BC)
model: a network trained by supervised learning to copy the moves of rule bots. The critic
starts random. For the first 51,200 steps the actor is frozen so that only the critic learns;
then both train.

### In our code

- **The BC model B2** (`experiments/B2.json`): `make_mlp` in `src/quack_rl/rl/offline.py`
  (Linear-ReLU-Linear-ReLU-Linear, hidden 256), trained by `fit_bc` (called from
  `run_bc_seed` in `src/quack_rl/rl/bc_run.py`) for 10 epochs with Adam, learning rate 1e-3,
  batch 256, on `data/datasets/rulebots/dataset.npz`. The loss is the masked cross entropy minus
  0.01 times the policy's entropy over the legal actions (`entropy_coef` 0.01,
  `masked_entropy`). The dataset: 1,836 games among 18 rule-bot settings, 205,236 decisions
  (`docs/analysis/2026-11-offline.md`, "Dataset"); two of the three presets are among the 18.
- **The copy**: `load_bc_into_actor` in `ppo_run.py` copies the BC keys `0.*` and `2.*` into the
  actor's `policy_net` layers 0 and 2, and `4.*` into `action_net`. No critic weight changes.
  `resolve_bc_path` puts the PPO seed into the path, so PPO seed k starts from BC seed k.
- **The warm-up**: `_make_callback` in `ppo_run.py`, at the end of each rollout, sets
  `requires_grad_(False)` on all actor parameters (`actor_parameters`) when the step count is at
  or below `critic_warmup_steps` (51,200), and turns them back on after. 51,200 / 1,024 = 50
  updates.

### What it does in our run

- During the warm-up the policy does not change, so the ratio r is 1, the approximate KL is 0
  and the early stop never fires: each of the 50 warm-up updates runs all 10 passes, 160 critic
  gradient steps each. Part 3 shows the KL and the clip fraction exactly 0 in that window for
  S3-S5.
- The BC start puts PPO at a level that from-scratch PPO never reached in the screenings:
  from-scratch S0-S2 scored 0.0011 to 0.0181, S7 (from scratch, early stop, S1's opponents and
  win/loss reward) 0.1714, S11 (B2 start) 0.5585. These arms differ in more than the start, so
  the gaps have no single cause.
- S11 gained +0.100 over its BC start (screening 5 result in `experiments/README.md`).

### Alternatives and why this one

- **From scratch**: tried (S0-S2, S6-S8), much lower (above).
- **Plain BC (B0) or BC with label smoothing (B1)** as the start: S9 (B0) scored 0.522 and S10
  (B1) 0.421 against S11's (B2) 0.559; S11 over S9 was not clear (paired difference +0.037,
  SE 0.040). The idea behind B1 and B2 was that a flatter (less sure) BC policy leaves PPO room to
  explore (`docs/specs/2026-11-09-screening-and-bc-start.md`, "Intent").
- **No warm-up**: without it, the first updates use advantages from a random critic, which can
  push the copied policy in random directions. The setup spec states this as the reason
  (`docs/specs/2026-11-07-rl-experiment-setup.md`, "PPO from BC"). L1 has no arm without warm-up,
  so its effect was not measured here.
- **A penalty for moving away from BC** (a KL term toward the BC policy): kept out on purpose, to
  keep one change per experiment (same spec).

### What research setups do

- AlphaGo [R7] started its policy network from supervised learning on human games, then improved
  it by policy gradient. AlphaStar [R16] started from supervised learning on human games too, and
  kept a KL term toward the supervised policy during RL.
- Nair et al. (AWAC) [R17] show that an actor pretrained by BC and then fine-tuned with a standard
  actor-critic method (SAC) still drops in performance at the start of fine-tuning, and tie it to
  errors in the critic. This is the kind of drop the warm-up is meant to avoid.
- Wołczyk et al. [R18] describe fine-tuning as a forgetting problem: the pretrained policy gets
  worse on states that fine-tuning does not visit early, and knowledge retention methods (for
  example a BC loss or kickstarting kept during fine-tuning) help.
- Jump-Start RL [R19] uses a prior policy differently: as a guide that plays the first part of
  each episode, so the learning policy starts near good states.

---

## 8. A fixed mix of rule bots, not self-play

### What it is

The opponent of each training game is one of the three preset rule bots, drawn with equal
probability. The opponents never change during training. The agent's seat (p1 or p2) is also
drawn per game.

### In our code

- `L1.json` lists `bot:topchip-draw20-pts6`, `bot:spendmost-draw20-pts6` and
  `bot:blackpurple-draw20-pts6`, weight 1 each.
- `OpponentMix` in `src/quack_rl/rl/opponents.py` builds one bot per spec and, on each
  `reset()`, picks one spec with `random.Random(seed).choice` over the list.
- The presets are `PRESET_BOTS` in `src/quack_rl/bots/presets.py`: the best setting of each of
  the three rule-bot strategies in the baseline tournament.

### What it does in our run

- From the agent's view the opponent is part of the environment. Because the bots are fixed, the
  environment does not change while the agent learns, which keeps PPO's assumptions simple.
- The agent learns to play well against these three bots, and its score is measured against the
  same three. A good score says nothing about other opponents, a human, or itself. Against
  `bot:random` every seed wins every evaluation game at every checkpoint (part 6), which is a
  sanity check, not a measure of strength.

### Alternatives and why this one

- **A wider mix** (S1: `bot:random`, the weakest setting of each strategy, and the presets):
  scored 0.0011 against S0's 0.0036 (both at the floor); S2's margin reward was chosen instead
  (part 1). Part 3 notes that S1 also beat `bot:random` less often than S0.
- **Self-play** against the agent's own earlier checkpoints: tried in #274
  (`docs/analysis/2026-11-selfplay.md`). That agent beat `bot:random` 78.3% of the time and lost
  all 600 games against the presets. It was a one-hour run from scratch with other settings, so
  it is no fair comparison with L1.
- **Why the fixed mix:** the project's bar is to beat the preset bots, and training against them
  points straight at it. It also needs no league machinery.

### What research setups do

- Two-player game research mostly trains by some form of self-play, because a fixed opponent
  can be exploited without becoming strong. AlphaGo's policy gradient stage played against
  randomly chosen earlier versions of itself [R7]. OpenAI Five played the latest policy against
  itself in 80% of games and older versions in 20% [R8]. AlphaStar used a league of agents,
  including ones trained only to find weaknesses of the main agents [R16].
- Lanctot et al. [R20] show that independently trained RL policies can overfit to the opponents
  they trained with, and propose PSRO (best responses to mixtures of past policies). NFSP [R21]
  combines RL with a supervised average of the agent's own past play to approach a Nash
  equilibrium in imperfect-information games.
- These are candidate topics for the Educational RL milestone (spec
  `docs/specs/2026-11-29-wrap-up-and-roadmap.md`, "Roadmap").

---

## 9. Greedy and sampled evaluation, the score, and the decision rule for L1

### What it is

A trained policy gives probabilities. It can be played **greedy** (always the most likely legal
action) or **sampled** (draw an action from the probabilities, as in training). The score of a
run is its mean greedy win rate against the three presets. The decision rule says before the run
what result counts as "L1 helps".

### In our code

- `PolicyBot` in `src/quack_rl/rl/policy_bot.py`: `mode="greedy"` calls
  `model.predict(..., deterministic=True)` with the mask; `mode="sampled"` draws from the masked
  softmax with a seeded generator (`sample_legal`).
- `evaluate` in `src/quack_rl/rl/evaluate.py`: game i uses chance seed `seed + i`, the agent sits
  at p1 in even games and p2 in odd ones, `win_rate` = (wins + draws / 2) / games, with a 95%
  Wilson interval.
- `ExperimentConfig` in `src/quack_rl/rl/experiment.py`: `live_eval_games` 50 (per checkpoint,
  opponent and mode, written to `eval.csv`), `final_eval_games` 200 and `final_eval_seed` 2026
  (the last checkpoint, written to `final_eval.csv`).
- The score: mean greedy `win_rate` over seeds x presets in `final_eval.csv` (part 6, "Scores").
  Sampled rows are reported, not scored.
- The decision rule ("Decision rule for L1" in `experiments/README.md`, written before the run):
  the agents are the final checkpoints; L1 helps when its mean score is above S11's 0.5585 and at
  least 3 of 4 seeds are not lower at the last checkpoint than at 962,560 (S11's end) in
  `eval.csv`; a decline (the curve below its 962,560 value at the last 3 checkpoints) goes to
  the owner.

### What it does in our run

- Result (part 6): score 0.5694 against 0.5585, but only 2 of 4 seeds (1 and 3) are not lower at
  the last checkpoint, so "L1 helps" fails. The decline rule does not trigger.
- Because every checkpoint is evaluated on the same chance seeds (`seed + i`), checkpoints are
  compared on the same deals, which lowers the noise of a difference between them.
- The evaluation at a checkpoint has 50 games per preset, 150 per seed: part 6 puts the noise of
  a 150-game win rate near 0.5 at about 0.04.
- Seed 1's last checkpoint scores 0.5700 in `eval.csv` (150 games) and 0.7117 in
  `final_eval.csv` (600 games). Part 6 calls this a gap of about 3 standard errors with no other
  explanation than the different deals.
- No sampled win rates of L1 are in the committed files (part 6 copies only the greedy rows).
  Unsure: whether the sampled policy (the one that plays the training games) scores close to the
  greedy one here; with an entropy of about 0.08 to 0.11 nats it may, but nothing committed
  shows it.

### Alternatives and why this one

- **Greedy as the score**: a deterministic agent gives the same move in the same state, which
  makes its play easy to compare and to watch. Unsure: the repo records no reason for scoring
  greedy and not sampled. The cost: the score measures
  a policy that never played a training game.
- **The best checkpoint instead of the last**: ruled out before the run, because picking the
  best of 22 checkpoints on 150 games each would pick on noise (`experiments/README.md`).
- **More seeds or more evaluation games**: limited by the laptop budget (`experiments/README.md`,
  "Step budget").

### What research setups do

- Agarwal et al. [R22] show that point estimates from a few runs mislead, and recommend interval
  estimates over runs, the interquartile mean, and performance profiles. Henderson et al. [R23]
  show that results can change with the random seed alone, and ask for more seeds and
  significance tests.
- Game research usually reports Elo or win rates against a fixed set of references (AlphaStar
  against human players on the ladder [R16]); a deterministic play mode for evaluation is common.

---

## What research setups add that L1 does not have

Each item is something common in research PPO setups that L1 does not use. None of them was
tested in this repo; whether any would help here is open.

| item | what it does | reference |
|---|---|---|
| Observation normalization | scale each input by a running mean and standard deviation (SB3 `VecNormalize`); L1 feeds raw counts and points | [R13] ("always use observation normalization"), [R5], [R11] |
| Reward scaling | divide rewards by a running estimate of the return's spread | [R5], [R11] |
| Value normalization | keep the critic's target on a fixed scale | [R13] (worth checking) |
| Learning-rate schedule | decay the learning rate to 0 over training; L1 keeps 3e-4 | [R1, Table 5], [R11]; [R13] calls it of secondary importance |
| Clip-range schedule | decay the clip range; L1 keeps 0.2 | [R1, Table 5] |
| Entropy bonus | keep the policy from collapsing too early; L1's coefficient is 0 | [R1, Table 5], [R3] |
| Small last policy layer | start with nearly uniform action probabilities; L1's actor last layer comes from BC | [R13] |
| Many parallel environments | larger, less correlated rollouts per update; L1 has one env | [R1], [R8] |
| Much larger budgets | OpenAI Five trained for 10 months on batches of about 2 million frames; L1 is 4.2 million steps per seed | [R8] |
| Layer normalization | keep activations on a stable scale between layers | [R24] |
| Recurrent or attention encoders | memory of past steps, structure of the board | [R8], [R16] |
| Self-play or a league | opponents that grow with the agent | [R7], [R8], [R16], [R20] |
| Keeping the BC knowledge | a KL or BC term toward the start policy during RL | [R16], [R18] |
| Resets against lost plasticity | reset part of the network to keep it able to learn | [R25], [R26] |
| More seeds, interval statistics | trustworthy comparisons | [R22], [R23] |

---

## Why L1 plateaued: candidate explanations

The fact (part 6): the greedy preset curve rises to about 0.58-0.60 at 577,536 and 770,048 steps,
then stays flat. The mean over the 17 checkpoints after 962,560 is 0.516 (min 0.3925, max
0.5783). Four times S11's budget gives the same level, not a better one.

Below are candidate explanations. None of them is settled; most were never tested. Each names
the committed evidence that speaks for or against it.

1. **The policy has stopped exploring.** The entropy coefficient is 0 (SB3 default, section 1),
   and the logged entropy falls from 0.1132 to 0.0781 nats over the five fifths (part 6, "PPO
   metrics"). A near-deterministic policy tries few alternatives, so PPO sees little evidence
   that another action would be better. Against: the entropy was already low at the start (the
   BC start with `entropy_coef` 0.01 was meant to be flat, yet the first fifth is 0.1132), and the
   curve still rose in the first 770,048 steps.

2. **The updates are small, and stay small.** About 3 passes per update, `approx_kl` 0.022-0.023
   and `clip_fraction` about 0.04 in every fifth (part 6). The early stop that saved the BC start
   (section 6) may also limit how far the policy can move per update. Unsure: no run of L1's length
   with a looser or no early stop exists, so whether it limits the plateau is untested. Against:
   4,136 small
   updates are many, and the extra 3.27 million steps after 962,560 did not move the level at
   all, which a "too slow" explanation would not predict.

3. **The learning signal per update is thin and noisy.** One reward per game, about 9.4 games per
   update (part 6, `games`), dice-like chance in every game, and a critic that explains about 75%
   of the return's variance (`explained_variance` 0.7083-0.7541, part 6). Unsure: the noise in
   the advantages may be as large as the effect of a better move; the size of either was not
   measured. Evidence for: the per-seed curves
   swing between about 0.32 and 0.71 from one checkpoint to the next (part 6, "Large swings per
   seed"), much more than the 0.04 evaluation noise, so the policy itself keeps changing without
   getting better.

4. **The constant learning rate keeps the policy moving.** With 3e-4 to the end (section 1),
   each update moves the policy by about the same amount early and late. The swings in point 3
   fit this. Unsure: no run with a decaying learning rate exists to compare.

5. **The setup has reached what it can learn against these three bots.** S11's level (0.5585)
   is close to where L1 ends (0.5694), and the BC start was already at about 0.46 (section 5).
   Unsure: this network, this input and this reward may not be able to express a much better
   strategy, or the game's chance may limit the win rate against decent bots. Evidence for: the plateau itself.
   Evidence against: none in the committed files; there is no known ceiling for this game
   against these bots. Unsure: how high a strong policy could get here.

6. **The reward is not the score.** Training pays the point margin; the score counts wins
   (section 4). In part 6 `mean_reward` stays slightly negative (-0.0484 to -0.0029 per fifth)
   while greedy evaluation wins about half the games. Unsure: training plays sampled moves and
   evaluation greedy ones, so the two numbers are not the same policy; the gap may come from that
   instead.

7. **The input makes some things hard to learn.** 1,529 raw, unnormalized inputs, 197 without
   an upper bound, 71% of them a flat map (section 5). Evidence: none from the run; the BC model
   learned from the same inputs. Unsure: whether normalization or a structured encoder would
   change the plateau.

8. **The network is losing its ability to learn.** Research reports that networks trained for a
   long time on changing targets can lose plasticity [R25] or overfit to early experience [R26].
   Evidence (part 6, "PPO metrics" and "Large swings per seed"), indirect and mostly against:
   `explained_variance` rises from 0.7083 in the first fifth to 0.7541 in the third and holds at
   0.7490 in the fifth, so the critic keeps fitting its targets as well as before; `approx_kl`
   stays at 0.0223-0.0233 and `clip_fraction` at 0.0359-0.0429 in every fifth, so each update
   still moves the policy by about the same amount; and the per-seed scores swing between about
   0.32 and 0.71 after 962,560 steps, so the policy keeps changing. A network that had lost its
   ability to learn would show a falling critic fit and shrinking policy changes; none of these
   numbers shows that. No direct measure exists (no dead-unit counts, no reset experiment).
   Unsure: these numbers measure how much the network moves, not whether it can still move
   toward a better policy, so they do not rule the candidate out.

9. **Evaluation noise hides small gains.** 150 games per checkpoint, 4 seeds. The paired
   difference L1 - S11 is +0.0108 with a standard error of 0.0728 (part 6, "Scores"): a gain of a
   few points would be invisible. Against: the mean over 17 checkpoints after 962,560 (0.516)
   is below S11's last four (0.576), which does not hint at a hidden gain.

---

## Open questions for the session

1. Why does PPO need the clipping at all, if `target_kl` already stops the update? What would
   happen with only one of the two?
2. What does an entropy of 0.08-0.11 nats mean in this game? At which kinds of decision is the
   policy unsure, and at which is it certain?
3. With a reward only at the end and about 108 decisions per game, how much credit does the draw
   decision in round 2 get compared with one in round 9? Should gamma be 1 here?
4. Is the point margin the right reward if the bar is a win rate? What would a win/loss reward do
   now that the policy starts from BC?
5. The critic warm-up was not tested on its own (no L1-like arm without it). How could we find
   out whether it matters, without a new long run?
6. Which of the plateau explanations above could be checked from the committed data or the
   existing run folders, and which need a new run?
7. Why did S10 (label smoothing) fall while S11 (entropy bonus) did not? Both made the BC policy
   less sure.
8. What would self-play add, given that the bar is "beat the three presets"? Would a policy that
   beats the presets also beat itself?
9. Seed 1 scores 0.57 on one set of deals and 0.71 on another. What does this tell us about how
   to compare agents, and how many games a fair comparison needs?
10. Of the items in "What research setups add", which one would you test first, and what would
    it tell you whichever way it comes out?

---

## References

- [R1] John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017).
  Proximal Policy Optimization Algorithms. arXiv:1707.06347.
- [R2] John Schulman, Sergey Levine, Philipp Moritz, Michael I. Jordan, Pieter Abbeel (2015).
  Trust Region Policy Optimization. arXiv:1502.05477.
- [R3] Volodymyr Mnih, Adrià Puigdomènech Badia, Mehdi Mirza, Alex Graves, Timothy P. Lillicrap,
  Tim Harley, David Silver, Koray Kavukcuoglu (2016). Asynchronous Methods for Deep Reinforcement
  Learning. arXiv:1602.01783.
- [R4] Antonin Raffin, Ashley Hill, Adam Gleave, Anssi Kanervisto, Maximilian Ernestus, Noah
  Dormann (2021). Stable-Baselines3: Reliable Reinforcement Learning Implementations. Journal of
  Machine Learning Research 22(268). https://jmlr.org/papers/v22/20-1364.html
- [R5] Logan Engstrom, Andrew Ilyas, Shibani Santurkar, Dimitris Tsipras, Firdaus Janoos, Larry
  Rudolph, Aleksander Madry (2020). Implementation Matters in Deep Policy Gradients: A Case Study
  on PPO and TRPO. arXiv:2005.12729.
- [R6] Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A. Rusu, Joel Veness, Marc G.
  Bellemare, et al. (2015). Human-level control through deep reinforcement learning. Nature 518.
  DOI 10.1038/nature14236.
- [R7] David Silver, Aja Huang, Chris J. Maddison, Arthur Guez, Laurent Sifre, George van den
  Driessche, et al. (2016). Mastering the game of Go with deep neural networks and tree search.
  Nature 529. DOI 10.1038/nature16961.
- [R8] OpenAI: Christopher Berner, Greg Brockman, Brooke Chan, Vicki Cheung, Przemysław Dębiak,
  et al. (2019). Dota 2 with Large Scale Deep Reinforcement Learning. arXiv:1912.06680.
- [R9] Chao Yu, Akash Velu, Eugene Vinitsky, Jiaxuan Gao, Yu Wang, Alexandre Bayen, Yi Wu (2021).
  The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games. arXiv:2103.01955.
- [R10] Shengyi Huang, Santiago Ontañón (2020). A Closer Look at Invalid Action Masking in Policy
  Gradient Algorithms. arXiv:2006.14171.
- [R11] Shengyi Huang, Rousslan Fernand Julien Dossa, Antonin Raffin, Anssi Kanervisto, Weixun
  Wang (2022). The 37 Implementation Details of Proximal Policy Optimization. ICLR Blog Track.
  https://iclr-blog-track.github.io/2022/03/25/ppo-implementation-details/
- [R12] John Schulman, Philipp Moritz, Sergey Levine, Michael Jordan, Pieter Abbeel (2015).
  High-Dimensional Continuous Control Using Generalized Advantage Estimation. arXiv:1506.02438.
- [R13] Marcin Andrychowicz, Anton Raichuk, Piotr Stańczyk, Manu Orsini, Sertan Girgin, Raphael
  Marinier, Léonard Hussenot, Matthieu Geist, Olivier Pietquin, Marcin Michalski, Sylvain Gelly,
  Olivier Bachem (2020). What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical
  Study. arXiv:2006.05990.
- [R14] Karl Cobbe, Jacob Hilton, Oleg Klimov, John Schulman (2020). Phasic Policy Gradient.
  arXiv:2009.04416.
- [R15] Andrew M. Saxe, James L. McClelland, Surya Ganguli (2013). Exact solutions to the
  nonlinear dynamics of learning in deep linear neural networks. arXiv:1312.6120.
- [R16] Oriol Vinyals, Igor Babuschkin, Wojciech M. Czarnecki, Michaël Mathieu, Andrew Dudzik,
  Junyoung Chung, et al. (2019). Grandmaster level in StarCraft II using multi-agent
  reinforcement learning. Nature 575. DOI 10.1038/s41586-019-1724-z.
- [R17] Ashvin Nair, Abhishek Gupta, Murtaza Dalal, Sergey Levine (2020). AWAC: Accelerating
  Online Reinforcement Learning with Offline Datasets. arXiv:2006.09359.
- [R18] Maciej Wołczyk, Bartłomiej Cupiał, Mateusz Ostaszewski, Michał Bortkiewicz, Michał Zając,
  Razvan Pascanu, Łukasz Kuciński, Piotr Miłoś (2024). Fine-tuning Reinforcement Learning Models
  is Secretly a Forgetting Mitigation Problem. arXiv:2402.02868.
- [R19] Ikechukwu Uchendu, Ted Xiao, Yao Lu, Banghua Zhu, Mengyuan Yan, Joséphine Simon, Matthew
  Bennice, Chuyuan Fu, Cong Ma, Jiantao Jiao, Sergey Levine, Karol Hausman (2022). Jump-Start
  Reinforcement Learning. arXiv:2204.02372.
- [R20] Marc Lanctot, Vinicius Zambaldi, Audrunas Gruslys, Angeliki Lazaridou, Karl Tuyls, Julien
  Perolat, David Silver, Thore Graepel (2017). A Unified Game-Theoretic Approach to Multiagent
  Reinforcement Learning. arXiv:1711.00832.
- [R21] Johannes Heinrich, David Silver (2016). Deep Reinforcement Learning from Self-Play in
  Imperfect-Information Games. arXiv:1603.01121.
- [R22] Rishabh Agarwal, Max Schwarzer, Pablo Samuel Castro, Aaron Courville, Marc G. Bellemare
  (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. arXiv:2108.13264.
- [R23] Peter Henderson, Riashat Islam, Philip Bachman, Joelle Pineau, Doina Precup, David Meger
  (2017). Deep Reinforcement Learning that Matters. arXiv:1709.06560.
- [R24] Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton (2016). Layer Normalization.
  arXiv:1607.06450.
- [R25] Shibhansh Dohare, J. Fernando Hernandez-Garcia, Qingfeng Lan, Parash Rahman, A. Rupam
  Mahmood, Richard S. Sutton (2024). Loss of plasticity in deep continual learning. Nature 632.
  DOI 10.1038/s41586-024-07711-7.
- [R26] Evgenii Nikishin, Max Schwarzer, Pierluca D'Oro, Pierre-Luc Bacon, Aaron Courville
  (2022). The Primacy Bias in Deep Reinforcement Learning. arXiv:2205.07802.

---

## Session notes

### Session 2026-12-07: sections 0-4 (stopped before section 5)

**Conclusions**

- L1 is S11 with 4.4x the budget, nothing else changed. `checkpoint_every` was doubled so the
  decision rule can compare at 962,560.
- In L1, `target_kl` does most of the braking (`epochs_run` about 3, `clip_fraction` about
  0.04). The clip is a per-sample safety net.
- B2's entropy bonus barely flattened BC (0.166 against B0's 0.164 after 10 epochs, `bc.csv`).
  Only label smoothing (B1, 0.44) did, and S10 from it scored lower. L1's start was nearly as
  sharp as plain BC.
- The rule bots are not fully deterministic: they sample in the shop (temperature 0.6), and the
  BC dataset mixes 18 settings. The draw/stop threshold BC learned is a blend of the draw limits
  0/20/40.
- One entropy number mixes phases. Draw/stop make up about 76% of dataset decisions
  (`dataset-stats.json`), so the logged entropy is mostly drawing.
- The explosion choice is structurally like a card choice: a one-off trade between two outcomes
  (for example "add two chips vs. gain X points"). BC copied it as one deterministic rule.
- Owner's guess: the L1 plateau most likely comes from the shop phase.
- PPO's per-step sampling explores mixtures ("60% red / 40% green"), not committed strategies.
- The critic sees only the state, not the action. A single advantage sample cannot separate luck
  from choice; it averages out only over many samples.
- gamma < 1 adds a bias toward fewer decisions per game: stopping earlier, and possibly buying
  fewer, higher-value chips. lambda already does most of the variance reduction (horizon 17
  against 20 decisions).
- `MARGIN_SCALE` 40 is too high. Between presets the median margin is 7 and the p95 is 20 (bot
  baseline tournament, `seats.parquet`). Owner's estimate for the expert-vs-novice gap: about 30.
- We want an agent that plays to win. Winning by a small, steady lead is a real strategy (like
  the chess analogy).
- L1's sampled final win rate is 0.504 against 0.569 greedy (local `final_eval.csv`, three
  presets, mean over seeds).

**Open questions**

- Is "zero training signal with win/loss" still true with a BC start? Probably not; arm R0 below
  would test it.
- How do similar games handle interference between phases in a shared network (actor and
  critic)? Research this before building any check.
- How well does the single critic value bag composition across phases?

**Possible work** (the owner decides what becomes an issue)

- Filed: #334, per-phase entropy of a PPO model (dataset states and own games). Added: the
  "Strategy-level exploration" bullet in the Educational RL candidate topics of
  `docs/specs/2026-11-29-wrap-up-and-roadmap.md`.
- Gradient-interference check between phases (cosine similarity of the per-phase gradients),
  after the research above.
- Research: afterstate values and averaging over chance, to separate luck from choice.
- An S11 + `ent_coef` 0.01 arm (test of plateau explanation 1).
- An S11 + gamma 1.0 arm (needs `gamma` in `ExperimentConfig` first).
- Reward arms against S11: R0 `win_loss`; R1 `tanh(m/15)`; R2 `0.5 * win + 0.5 * m/40`;
  R3 `0.5 * win + 0.5 * tanh(m/15)`. Watch the sampled win rate and `explained_variance`.
  Annealing comes later.

**Doc errors found**

- Section 9 says no sampled L1 win rates exist. They are in the local run folders, just not
  committed.
- Section 7 and plateau explanation 1 say the B2 start "was meant to be flat". It was not
  flatter than B0 in practice; the doc could say so.

**Next session:** continue at section 5 (the network and the observation).
