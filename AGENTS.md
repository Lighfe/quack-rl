# quack-rl

Hooks of the agent-graph-kit plugin check the handoff calls (see `docs/process.md`).

## Documents

- `docs/process.md` - how work is organized. Read it before you start a task.
- `docs/task-template.md` - the template for a groomed issue
- `docs/team/` - the role definitions (orchestrator, planner, PM, software engineer, QA engineer)
- `docs/team/planner.md` - the planner: intake and stage set-up in the main session started with `/stage-start`, and the stage review as a subagent

## Commands

- `gh issue list --state open --label ready --search "-label:later -label:needs-owner" --limit 500` - list the issues the loop may work on
- `gh issue view <number> --comments` - read an issue and its comments
- `gh issue comment <number> --body-file <file>` - add a comment to an issue
- `gh issue edit <number> --add-label <label>` / `--remove-label <label>` - change labels
- `gh issue close <number>` - close an issue: the orchestrator closes a task issue after `## QA: PASS` (see `docs/team/orchestrator.md`), and the planner closes a finished stage issue (all its sub-issues closed) at stage set-up (see `docs/team/planner.md`)
- `cd frontend && bun install && bun run dev` - run the frontend app (the submodule `frontend/`; use `bun`, not `npm`)

Lovable project: 34424226-c265-4c0c-a695-30527093b97c

Test command: uv run --with pytest pytest. Never report tests as passed if no test ran.
QA groups: rl, web, monitor

Fast subset for the inner loop: `uv run --with pytest pytest -m "not slow"`. It skips the tests marked `slow` and is not the "done" gate: only the full command above is. The engineer runs the fast subset while working and the full command once before `## Engineer: DONE`.

Do not add `-q` to these test commands: `pyproject.toml` already sets `addopts = "-q"`, and an extra `-q` hides the pass-count line. For a count line under the memory cap (defined in the section "Memory-heavy jobs" of [`docs/team/software-engineer.md`](docs/team/software-engineer.md#memory-heavy-jobs)), run the command as written or add `-o addopts=""`.

## Skills and subagents

- Project skills go to `.agents/skills/<name>/SKILL.md`. `.claude/skills` is a directory with one symlink per skill, `.claude/skills/<name>` pointing to `../../.agents/skills/<name>`, added together with each skill.
- `quack_rule_changes` (`.agents/skills/quack_rule_changes/SKILL.md`): load it when a game rule, a ruleset version, a colour or a shop item changes or is added. Not for RL training or notebook edits alone.
- `rl-tutor` (`.agents/skills/rl-tutor/SKILL.md`): load it when the owner asks to go through, learn or be tutored on an RL topic or a `docs/learn/` doc. It runs in a main session with the owner. Not for training runs, evaluation runs or code changes.
- The subagents come from the agent-graph-kit plugin. There is no `.claude/agents/` folder. The role files are in `docs/team/`.
- When the owner asks for a Codex review, use the `codex-review` skill.

## Learning work

- A stage that adds or tests an RL method includes a learning task: an explainer in `docs/learn/` on the method and its decisions, gone through with the owner in a session with the `rl-tutor` skill.
- A method that misses its bar gets a written conclusion of why: it fails here (with the cause, as far as known), or it does not fit this game, with the evidence (files, runs, numbers). Not a bare "we have it" or "it did not work".
- The stage review of such a stage adds a short "What we learned" paragraph to its purpose check.

## Rules

### Folders

- Specs go to `docs/specs/`. Plans go to `docs/plans/`.
- These paths override the default paths of the superpowers skills.

### Superpowers

Use these skills:

- brainstorming, writing-plans (upstream: idea → spec → plan → issues). The planner role (`docs/team/planner.md`) uses them, in the main session started with `/stage-start`. Plan tasks become issues in `docs/task-template.md` format (see Intake in `docs/process.md`).
- test-driven-development (technique for the engineer role)
- verification-before-completion (prose version of the "done" gate)
- requesting-code-review, receiving-code-review (technique for the reviewer role; the reviewer role is not defined yet, do not invent it)
- using-git-worktrees (parallel mode; parallel mode is not defined yet, do not invent it)

Do not use these skills: subagent-driven-development, executing-plans.

Reason: these two skills are a second orchestrator. They make their own rulings without asking the human. This conflicts with `docs/process.md`, which defines when to escalate to the owner.

If a skill offers one of these two skills as the next step, do not accept. Turn the plan into issues and follow `docs/process.md`.

### Public repo

- Never put secrets in commits, issue bodies, issue comments or reports. Keys stay in the user environment. Redact sensitive output. Use synthetic examples.

### Lovable

- Lovable messages and credits in the project `quacks-frontend` need no owner approval. A `Permissions:` line that names them is set by default (write it with ` - set`); never escalate or add `needs-owner` for them.
