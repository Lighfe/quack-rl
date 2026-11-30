# Kit report: guard G5 has no direct fallback path during a known Codex outage

Source issue: https://github.com/Lighfe/quack-rl/issues/316
Found in: the stage review of #296, https://github.com/Lighfe/quack-rl/issues/296#issuecomment-6726938287; again in the stage review of #322, https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154
Checked against: the hook files of the installed agent-graph-kit plugin, version 0.2.2. Paths are relative to the plugin root. The hooks are not copied into quack-rl.

Result: the one point remains for upstream. The owner decides on #316 whether to ask for the change.

## Point 1: G5 lets the `qa-engineer` fallback run only after a `## QA: UNAVAILABLE` on the same issue

- Hook file and line: `hooks/issue_state.py` lines 671-675 (function `g5`), reached from `hooks/issue_state.py` line 735 (`_role_checks`, the qa role with agent `qa-engineer`)
- Problem: G5 allows a `qa-engineer` launch only when the issue's current result is `## QA: UNAVAILABLE`. When Codex is known to be down (a usage limit with a known reset time), the loop must still run `scripts/qa-codex` once on every issue, only to post `## QA: UNAVAILABLE`, before the fallback may run. In quack-rl this happened 6 times in stage #296 (#290-#295), 5 times in stage #309 and 3 times in stage #322 (#318-#320): 14 qa-codex launches in three stages whose only output was UNAVAILABLE, all for the same usage limit. In stage #296 the owner said to use the fallback for the rest of the stage, and G5 denied the direct launch with "G5: current result is ## Engineer: DONE, expected ## QA: UNAVAILABLE".
- Evidence: https://github.com/Lighfe/quack-rl/issues/296#issuecomment-6726938287 (stage review of #296, the deny and the 6 UNAVAILABLE results), https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154 (stage review of #322, the count of 14), filed as https://github.com/Lighfe/quack-rl/issues/316
- Proposed fix: let G5 also allow a `qa-engineer` launch after `## Engineer: DONE` when a known outage holds. Two possible signals: (a) the newest `## QA: UNAVAILABLE` on any issue of the repo names a reset time that is still in the future (in quack-rl each of these UNAVAILABLE results gave the reason "Codex usage limit reached" with the reset time); or (b) an owner marker, for example an owner comment `## Owner: QA FALLBACK until <time>` on the stage issue. Signal (b) keeps the decision with the owner, as in #296. Add a hook test: during a known outage, a `qa-engineer` launch after `## Engineer: DONE` passes; without one, it is still denied.

Still applies after 0.2.2: yes

`hooks/issue_state.py` lines 671-675 (version 0.2.2):

```python
def g5(call: Call, facts: Facts) -> str | None:
    _, marker, found = _current(facts.issue)
    if marker == UNAVAILABLE:
        return None
    return f"G5: current result is {found}, expected {UNAVAILABLE}"
```

`hooks/issue_state.py` line 735 (version 0.2.2):

```python
            return (g5,)  # only the qa-engineer subagent can be continued (docs/specs/agent-graph-kit.md#guarded-calls, docs/specs/agent-graph-kit.md#continuation)
```

## Points for upstream

- Point 1: `hooks/issue_state.py` G5, a fallback path during a known Codex outage (the owner decides on #316 whether and with which signal)
