# Kit report: PM criteria tools, browser checks, QA GitHub access, background shells

Source issue: https://github.com/Lighfe/quack-rl/issues/280
Found in: the stage review of #267, https://github.com/Lighfe/quack-rl/issues/267#issuecomment-6629880506
Checked against: the kit copies in quack-rl after the update to agent-graph-kit 0.2.2 (commit `0766624`). The quack-rl copies of `docs/team/pm.md` and `docs/team/qa-engineer.md` carry a few local lines (records of the game, the browser-check start commands), so the line numbers below are for the quack-rl copy; the template line is named where it differs. Template files: `templates/docs/team/pm.md` and `templates/docs/team/qa-engineer.md` of the 0.2.2 plugin.

Result: mixed. Point 3 is fixed in 0.2.2. Points 1, 2 and 4 remain for upstream.

## Point 1: no PM check that criterion commands use only declared tools

- Kit file and section: `docs/team/pm.md`, section "Criteria QA can check" (lines 82-95; same lines in the template). The rule is missing, so there is no line to cite.
- Problem: the PM can write a criterion whose command uses a tool that is not in the lockfile or the QA set-up. QA then fails it as an undeclared dependency (`docs/team/qa-engineer.md` line 26). In quack-rl #266 a criterion used `uv run --with pytest-repeat`, which is neither in `uv.lock` nor in the offline QA cache, while the same issue forbade adding it. This caused two returns.
- Evidence: https://github.com/Lighfe/quack-rl/issues/267#issuecomment-6629880506 (stage review of #267, which names #266), filed as https://github.com/Lighfe/quack-rl/issues/280
- Proposed fix: add a case to the list in "Criteria QA can check", next to c): "e) A tool that is not in the lockfile or the QA set-up (QA does not install anything and fails such a criterion as an undeclared dependency): every command in a criterion uses only tools from the lockfile or the QA set-up, or the issue adds the tool to the lockfile first."

Still applies after 0.2.2: yes

This command prints nothing:

```
grep -n -iE "lockfile|lock file" docs/team/pm.md
```

The QA side of the rule exists, `docs/team/qa-engineer.md` line 26 (template line 24):

> Do not install anything. If you need a tool that is not in the lockfile or the set-up, the criterion fails (undeclared dependency).

## Point 2: PM item d) on browser checks disagrees with the QA browser-check rule

- Kit file and line: `docs/team/pm.md` line 89 (item d; same line in the template), against `docs/team/qa-engineer.md` line 28 (template line 26)
- Problem: item d) tells the PM to avoid a browser check because "the Codex sandbox may block it". The QA role file says Codex QA runs the browser check itself, headless with Playwright, and that the sandbox allows local binding. So the PM writes around a check that the default checker can do, and the two role files give opposite pictures of Codex QA.
- Evidence: https://github.com/Lighfe/quack-rl/issues/267#issuecomment-6629880506 (stage review of #267), filed as https://github.com/Lighfe/quack-rl/issues/280
- Proposed fix: reword d) so it matches the QA rule, for example: "d) A browser check: QA under `scripts/qa-codex` runs it headless with Playwright (see "Browser check" in `docs/team/qa-engineer.md`); the fallback `qa-engineer` may have no browser. Name the page and what it must show; when the fallback runs without a browser, the criterion says QA does not repeat it."

Still applies after 0.2.2: yes

`docs/team/pm.md` line 89:

> - d) A browser check (the fallback QA has no browser, and the Codex sandbox may block it): write a check that needs no browser, or the criterion says QA does not repeat it

`docs/team/qa-engineer.md` line 28 (start of the line):

> Browser check. If your tool list has a browser tool, start the app and run the browser check in one command. A background process does not survive into your next command. Without a browser tool (for example under Codex), run a headless browser check with Playwright: the QA sandbox allows local binding on `localhost` and `127.0.0.1`. Run the whole check in one command:

## Point 3: QA's GitHub access, `pm.md` against `qa-engineer.md`

- Kit file and line: `docs/team/pm.md` line 84 (same line in the template), against `docs/team/qa-engineer.md` line 46 (template line 43)
- Problem: before 0.2.2, `pm.md` said "QA has no GitHub access", while `qa-engineer.md` said "Outside Codex, read the state with `gh`".
- Evidence: https://github.com/Lighfe/quack-rl/issues/267#issuecomment-6629880506 (stage review of #267), filed as https://github.com/Lighfe/quack-rl/issues/280
- Proposed fix: none needed. `pm.md` line 84 now separates `scripts/qa-codex` (no GitHub access) from the fallback `qa-engineer` (uses `gh`), which agrees with `qa-engineer.md` line 46.

Still applies after 0.2.2: no

`docs/team/pm.md` line 84 (start of the line):

> QA under `scripts/qa-codex` (the default checker) has no GitHub access; the fallback `qa-engineer` reads and posts with `gh`.

`docs/team/qa-engineer.md` line 46 (end of the line):

> Outside Codex, read the state with `gh`.

## Point 4: QA does not stop its own background shells

- Kit file and section: `docs/team/qa-engineer.md`, the rules before "Your output is a verdict" (lines 12-37; template lines 12-34). The rule is missing, so there is no line to cite.
- Problem: after quack-rl #209 a QA agent waited on a test run in a background shell and ended without stopping that shell. The browser check stops its own two processes (step 6), but no general rule tells QA to stop its background shells before it posts its result. `docs/team/software-engineer.md` has such a rule for the engineer (section "Test runs and background commands"); the QA file does not point to it.
- Evidence: https://github.com/Lighfe/quack-rl/issues/267#issuecomment-6629880506 (stage review of #267, which names #209), filed as https://github.com/Lighfe/quack-rl/issues/280
- Proposed fix: add after the "Test run" list: "When you run a command in the background, wait for it to end through its completion notice, or stop it, before you post your result. Never post while a background shell of yours still runs."

Still applies after 0.2.2: yes

This command prints nothing:

```
grep -n -iE "background (shell|job|command)" docs/team/qa-engineer.md
```

The only stop rule in the file is for the browser check, `docs/team/qa-engineer.md` line 35:

> 6. Stop both processes, also when the script fails (for example with `trap '<stop both>' EXIT`)

## Points for upstream

- Point 1: `docs/team/pm.md`, "Criteria QA can check": add the declared-tools case
- Point 2: `docs/team/pm.md` line 89, item d): match the QA browser-check rule
- Point 4: `docs/team/qa-engineer.md`: add the rule to stop one's own background shells before the result

Point 3 needs no upstream report.
