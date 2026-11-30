# Kit report: a spend waiver in AGENTS.md does not reach the `Permissions:` rules

Source issue: https://github.com/Lighfe/quack-rl/issues/315
Found in: the stage review of #296 (prompt audit, high confidence), https://github.com/Lighfe/quack-rl/issues/296#issuecomment-6726938287
Checked against: the kit copies in quack-rl after the update to agent-graph-kit 0.2.2 (commit `0766624`). `docs/team/planner.md` is identical to `templates/docs/team/planner.md` of the 0.2.2 plugin; the quoted `docs/team/pm.md` lines are the same in `templates/docs/team/pm.md`.

Result: the one point remains for upstream.

## Point 1: `Permissions:` rules in `pm.md` and `planner.md` have no waiver for a spend that `AGENTS.md` names

- Kit files and lines: `docs/team/pm.md` line 103 (section "Permissions"); `docs/team/planner.md` line 78 (Intake step 6) and line 113 (Stage set-up step 5). The project side is quack-rl's own `AGENTS.md` line 73 (section "Lovable"), which is not a kit file.
- Problem: a project's `AGENTS.md` may name a spend that needs no owner approval. quack-rl's `AGENTS.md` says a `Permissions:` line that names Lovable messages and credits is set by default (written with ` - set`) and is never escalated. But the kit's `Permissions:` rules know no such waiver: the PM posts `## PM: NEEDS OWNER` for every entry without ` - set` and adds ` - set` only from an owner comment, and the planner asks the owner "Is this entry added?" for every write outside the repo. The kit honours a spend waiver from `AGENTS.md` only in the follow-up label rule (`docs/team/planner.md` line 125) and in the frontend lane spend rule (`docs/team/software-engineer.md` line 81). An agent that follows the role file breaks the project rule, and the other way round.
- Evidence: https://github.com/Lighfe/quack-rl/issues/296#issuecomment-6726938287 (stage review of #296), filed as https://github.com/Lighfe/quack-rl/issues/315
- Proposed fix: give the `Permissions:` rules the same waiver the label rule has. In `pm.md` "Permissions": "An entry for a spend that the project's `AGENTS.md` names as needing no owner approval is written with ` - set` and needs no owner comment; never post `## PM: NEEDS OWNER` for it." In `planner.md` Intake step 6 and Stage set-up step 5: "Skip the question 'Is this entry added?' for such an entry; write it with ` - set`." The waiver does not cover a credit or spend-limit pause, which stays an owner decision as `software-engineer.md` says. (The other side of the choice, narrowing the `AGENTS.md` line, is a quack-rl decision and not an upstream change.)

Still applies after 0.2.2: yes

`docs/team/pm.md` line 103 (middle of the line):

> When any entry other than `none` has no ` - set`, post `## PM: NEEDS OWNER` and name each such entry and where the owner adds an Auto mode allow entry (the output of `/agk:setup` in a plugin project, the README in the kit repo). Add ` - set` to an entry only from an owner comment (`authorAssociation` `OWNER`) that says it is set, for example a `## Owner: RESUME`.

`docs/team/planner.md` line 78:

> - Ask the owner a separate question for each such entry: "Is this entry added?" A confirmation of the stage does not count as the answer. Add ` - set` to the entry only after the owner answers that the entry is added. If the owner says it is not added, or does not answer, leave the sub-issue with `later`, do not relabel it, and do not add ` - set`

`docs/team/planner.md` line 113 (start of the line):

> - For each entry that is not `none` and is a write by an agent to a system outside the repo files, print the ready-to-paste Auto mode entry text as in Intake step 6

The waiver exists only in the label rule, `docs/team/planner.md` line 125:

> - A spend that the project's `AGENTS.md` names as needing no owner approval (for example Lovable credits) is no reason for `needs-owner`. The hooks, the project settings files in `.claude/` and the QA sandbox arguments still give `needs-owner`

The project side, `AGENTS.md` line 73:

> - Lovable messages and credits in the project `quacks-frontend` need no owner approval. A `Permissions:` line that names them is set by default (write it with ` - set`); never escalate or add `needs-owner` for them.

## Points for upstream

- Point 1: `docs/team/pm.md` "Permissions" and `docs/team/planner.md` Intake step 6 and Stage set-up step 5: add the `AGENTS.md` spend waiver
