# Wrap-up of the PPO screening line: implementation plan

> Tasks become issues in `docs/task-template.md` format (Intake in `docs/process.md`). Do not
> use subagent-driven-development or executing-plans (`AGENTS.md`).

**Goal:** record L as L1 and make its best seed playable as `agent:ppo`, explain the L1 setup in
a doc, add a tutor skill and a learning rule, and clean up the backlog.

**Architecture:** mostly docs. Code changes are the L1 rename (config, tests, run script) and
the `seats.parquet` check of the tournament verify sample. Run data and agents live in the
git-ignored `data/` folder and are changed in place.

**Tech stack:** Python 3.12, pydantic, sb3-contrib, polars; Markdown docs; Claude Code skills.

**Spec:** `docs/specs/2026-11-29-wrap-up-and-roadmap.md`

## Global constraints

- Test command: `uv run --with pytest pytest`; fast subset `uv run --with pytest pytest -m "not slow"`.
- No training run in this stage.
- No edit of the copied kit files (`docs/process.md`, `docs/team/*`).
- Historic records (the run logs in `data/experiments/`, commit messages) are not rewritten.
- No secrets in docs, reports or comments.

## Review focus

1. A resume of L1 after the rename: `run_experiment.py --config experiments/L1.json --resume`
   must accept `data/experiments/L1/` (ids match). Covered in task 1 by a test on a tiny run
   folder, not on the real data.
2. A stale `L` reference left in a tracked file (README anchors, test keys, the run script's
   paths). Task 1 greps for it.
3. A paper reference in the explainer that does not exist or is wrong. Task 2: only checked
   references.
4. The tutor skill editing files beyond the doc's "Session notes". Task 3 states the limit in
   the skill.
5. A kit report that proposes a fix already made in kit 0.2.2. Task 6 checks each against the
   current copy.

---

### Task 1: L1 record

**Files:**
- Rename: `experiments/L.json` -> `experiments/L1.json` (`"id": "L1"`)
- Modify: `experiments/README.md`, `tests/test_experiment_configs.py`, `scripts/run_long.sh`
  (config path, log labels, `AGENT_PREFIX` default `l1`), `scripts/save_run_agent.py` (docstring)
- Modify: `docs/analysis/2026-11-screening.md` (new part 6 "Long run L1")
- Modify: `docs/specs/2026-11-11-ppo-update-size.md` (correction notes at lines 14 and 144 only)
- Data (git-ignored): `data/experiments/L/` -> `data/experiments/L1/` with `id` `L1` in each
  `config.json`; `data/agents/long-s11-seed<k>/` -> `data/agents/l1-seed<k>/`; new
  `data/agents/ppo/`

**Interfaces:**
- Produces: `experiments/L1.json`; seats `agent:ppo`, `agent:l1-seed0` .. `agent:l1-seed3`;
  part 6 of the screening record (task 2 reads it).

- [ ] Rename the config and update the tests (`EXPECTED` key `L1`, baseline `S11`); run the fast
  subset.
- [ ] Rename the run folder and the ids; check with a resume dry check (the config comparison of
  `run_ppo_seed`) on a tiny trial folder in the tests, not on the real data.
- [ ] Recompute the table of the spec ("Facts this stage starts from") from the run folders;
  apply the decision rule; write the README result line and part 6 with the sense check.
- [ ] Remove the `long-s11-seed<k>` agent folders and save `l1-seed<k>` and `ppo` (highest
  final score) with `scripts/save_run_agent.py`; check that `list_opponents` shows them.
- [ ] `git grep -n -w L` over `experiments/ scripts/ tests/` shows no experiment reference left.
- [ ] Full test command passes. Commit.

### Task 2: L1 explainer

**Files:** Create `docs/learn/l1-ppo-from-bc.md`. Blocked by task 1.

- [ ] One section per decision listed in spec R2; each names the code location, the reason, the
  alternatives, the paper, and what research setups do.
- [ ] Section "What research setups add that L1 does not have"; section "Open questions for the
  session".
- [ ] Every code fact checked against the code; every reference checked; unsure points marked.
- [ ] Commit.

### Task 3: Tutor skill and learning rule

**Files:** Create `.agents/skills/rl-tutor/SKILL.md`, symlink `.claude/skills/rl-tutor`; modify
`AGENTS.md` (sections "Skills and subagents" and new "Learning work"). Blocked by task 2.

- [ ] Skill with a `description` that names its trigger (the owner asks to go through or learn
  an RL topic or a `docs/learn/` doc) and the behaviour and limits of spec R3.
- [ ] `AGENTS.md` rule as spec R3.
- [ ] Symlink resolves; full test command passes. Commit.

### Task 4: existing doc issues

#278 (widened by #299 and the agent-layout sentence), #226 (keep, with the content of #177),
#279. Each issue is its own sub-issue with its own criteria; #279 comes after task 3 (both edit
`AGENTS.md`).

### Task 5: #49

As its body stands.

### Task 6: Kit reports

**Files:** Create `docs/kit-reports/<issue or topic>.md`, one per problem of spec R4.

- [ ] For each: kit file and line in the current copy, problem, evidence links, proposed fix,
  "still applies after 0.2.2: yes/no".
- [ ] Commit.
