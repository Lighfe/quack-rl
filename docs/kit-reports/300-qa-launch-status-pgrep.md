# Kit report: QA launch line, process status label, pgrep wait loop

Source issue: https://github.com/Lighfe/quack-rl/issues/300
Found in: the stage review of #277, https://github.com/Lighfe/quack-rl/issues/277#issuecomment-6694916735
Checked against: the kit copies in quack-rl after the update to agent-graph-kit 0.2.2 (commit `0766624`). These copies are identical to `templates/docs/process.md`, `templates/docs/team/orchestrator.md` and `templates/docs/team/software-engineer.md` of the 0.2.2 plugin.

Result: mixed. Point 1 is fixed in 0.2.2. Points 2 and 3 remain for upstream.

## Point 1: `docs/team/orchestrator.md` line 5, how QA runs

- Kit file and line: `docs/team/orchestrator.md` line 5 (template `templates/docs/team/orchestrator.md`)
- Problem: before 0.2.2, line 5 said "Launch the PM, the engineer and QA as subagents". That disagreed with the Verify rows of the same file and with `docs/process.md`: QA runs as the Bash call `scripts/qa-codex`, and the `qa-engineer` subagent runs only after `## QA: UNAVAILABLE`.
- Evidence: https://github.com/Lighfe/quack-rl/issues/277#issuecomment-6694916735 (stage review of #277), filed as https://github.com/Lighfe/quack-rl/issues/300
- Proposed fix: none needed. Line 5 now names `scripts/qa-codex` and calls `qa-engineer` the fallback.

Still applies after 0.2.2: no

`docs/team/orchestrator.md` line 5:

> - Launch the PM and the engineer as subagents, one step at a time. QA runs as a Bash call to `scripts/qa-codex`; the `qa-engineer` subagent is the fallback. At stage end, launch the planner as a subagent for the stage review

## Point 2: `docs/process.md` line 5 starts with "Status:"

- Kit file and line: `docs/process.md` line 5 (template `templates/docs/process.md`)
- Problem: the line starts with the label "Status:". A status label reads like a past or temporary state of the project (as in "Status: draft"), while the sentence states a permanent fact about the kit: the hooks check the guarded calls, and this document is the main description of the rules.
- Evidence: https://github.com/Lighfe/quack-rl/issues/277#issuecomment-6694916735 (stage review of #277), filed as https://github.com/Lighfe/quack-rl/issues/300
- Proposed fix: drop the label and keep the sentence, for example: "The hooks check the guarded calls and deny a call that is not allowed. This document is the main description of the rules."

Still applies after 0.2.2: yes

`docs/process.md` line 5:

> Status: the hooks check the guarded calls and deny a call that is not allowed. This document is the main description of the rules.

## Point 3: no rule against a `pgrep -f` wait loop in `docs/team/software-engineer.md`

- Kit file and section: `docs/team/software-engineer.md`, section "Test runs and background commands" (lines 29-33; template `templates/docs/team/software-engineer.md`). The rule is missing, so there is no line to cite.
- Problem: in quack-rl #85 an engineer waited for a background job with a watcher of the form `until ! pgrep -f <pattern>; do ...; done`. The pattern also matched the watcher's own command line, so the loop never ended, and the orchestrator had to stop it. The section says to wait for a background command to end, but not how. The safe way is the completion notice of the Bash tool's `run_in_background` option.
- Evidence: https://github.com/Lighfe/quack-rl/issues/277#issuecomment-6694916735 (stage review of #277, which names #85), filed as https://github.com/Lighfe/quack-rl/issues/300
- Proposed fix: add one bullet to "Test runs and background commands": "Wait on a background job through its completion notice (`run_in_background`). Do not poll with a `pgrep -f` loop: its pattern also matches the loop's own command line, so the loop never ends."

Still applies after 0.2.2: yes

This command prints nothing:

```
grep -n pgrep docs/team/software-engineer.md
```

The nearest existing line, `docs/team/software-engineer.md` line 32, says to wait but not how:

> - When a command runs in the background, wait for it to end before the hand-back, or stop it when it is a command that does not end by itself (for example a server or a watcher)

## Points for upstream

- Point 2: `docs/process.md` line 5, drop the "Status:" label
- Point 3: `docs/team/software-engineer.md`, add the completion-notice rule against `pgrep -f` wait loops

Point 1 needs no upstream report.
