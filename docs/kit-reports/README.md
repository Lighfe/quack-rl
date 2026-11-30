# Kit reports

Write-ups of known problems in the agent-graph-kit files that quack-rl uses: the copied kit files (`docs/process.md`, `docs/team/*`) and the plugin hooks. Each report is checked against agent-graph-kit 0.2.2 and is ready for the owner to file upstream. No agent writes to the agent-graph-kit repository; the owner files the reports and decides on the quack-rl issues.

Each report has one section per point, with the kit file and line, the problem, the evidence, a proposed fix and a line `Still applies after 0.2.2: yes` or `no` with the quoted text. Copied files are cited by their quack-rl path; hook files by their path relative to the plugin root.

| Report | Source | Summary | Still applies after 0.2.2 |
|---|---|---|---|
| [300-qa-launch-status-pgrep.md](300-qa-launch-status-pgrep.md) | [#300](https://github.com/Lighfe/quack-rl/issues/300) | Orchestrator QA launch line (fixed), "Status:" label in `process.md`, no rule against a `pgrep -f` wait loop | mixed: points 2, 3 yes; point 1 no |
| [280-pm-qa-role-gaps.md](280-pm-qa-role-gaps.md) | [#280](https://github.com/Lighfe/quack-rl/issues/280) | PM check for undeclared tools, PM item d) on browser checks, QA GitHub access (fixed), QA background shells | mixed: points 1, 2, 4 yes; point 3 no |
| [315-lovable-permissions-rule.md](315-lovable-permissions-rule.md) | [#315](https://github.com/Lighfe/quack-rl/issues/315) | `Permissions:` rules in `pm.md` and `planner.md` ignore a spend waiver named in `AGENTS.md` | yes |
| [316-guard-g5-known-outage.md](316-guard-g5-known-outage.md) | [#316](https://github.com/Lighfe/quack-rl/issues/316) | Guard G5 allows the `qa-engineer` fallback only after a `## QA: UNAVAILABLE` on the same issue, also during a known Codex outage | yes |
| [227-guard-g1-sendmessage.md](227-guard-g1-sendmessage.md) | [#227](https://github.com/Lighfe/quack-rl/issues/227) | Guard G1 counts a `SendMessage` to a running agent as a second launch without a result | yes |
| [322-qa-browser-check-and-install.md](322-qa-browser-check-and-install.md) | [#322 stage review](https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154) | QA browser check step 2 reads as a second dev server; "Do not install anything" against a `uv run --with` test command | yes (both points) |

No report has every point at `no`, so none proposes closing its quack-rl issue. The two mixed reports (300, 280) list the points that remain for upstream at their end.
