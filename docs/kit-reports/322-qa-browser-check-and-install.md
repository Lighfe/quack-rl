# Kit report: QA browser check starts the dev server twice; "Do not install anything" against the test command

Source: two findings of the stage review of #322, https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154 (section "Doc drift", "New findings"). No separate quack-rl issue was filed for them.
Checked against: the kit copy `docs/team/qa-engineer.md` in quack-rl after the update to agent-graph-kit 0.2.2 (commit `0766624`), and `templates/docs/team/qa-engineer.md` of the 0.2.2 plugin. The stage review cited the template line numbers (24 and 28-29); the quack-rl copy has two more lines above, so the same text is at lines 26 and 30-31 there.

Result: both points remain for upstream.

## Point 1: browser check step 2 reads as a second dev server

- Kit file and lines: `docs/team/qa-engineer.md` lines 30-31 (template lines 28-29)
- Problem: step 1 starts the app, and in the quack-rl copy it already names `bun run dev --host 127.0.0.1`. Step 2 then says "Start a Vite dev server with `--host 127.0.0.1`", which reads as a second server. Step 2 is really the reason for the `--host` flag of step 1. In quack-rl the duplication came from merging a local fix (`ce2f293`) with the kit's version (`b3e7f89`), but the template has the same shape: its step 1 starts "the service and the app", and its step 2 starts a Vite dev server again.
- Evidence: https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154 (stage review of #322, finding `docs/team/qa-engineer.md:28-29`, medium)
- Proposed fix: merge step 2 into step 1 and renumber, for example in the template: "1. Start the service and the app. Take their start commands from `AGENTS.md`; when `AGENTS.md` names none, from the newest `## Engineer: DONE`. Start a Vite dev server with `--host 127.0.0.1`: with the default host `::`, Vite looks up the network interfaces, the sandbox blocks that lookup, and the start exits 1."

Still applies after 0.2.2: yes

`docs/team/qa-engineer.md` lines 30-31:

> 1. Start the game service (`uv run --group web quack-rl serve`) and the app (`bun run dev --host 127.0.0.1` in `frontend/`) when the check needs them
> 2. Start a Vite dev server with `--host 127.0.0.1`. With the default host `::`, Vite looks up the network interfaces, the sandbox blocks that lookup, and the start exits 1

The template, `templates/docs/team/qa-engineer.md` lines 28-29 (version 0.2.2):

> 1. Start the service and the app. Take their start commands from `AGENTS.md`; when `AGENTS.md` names none, from the newest `## Engineer: DONE`
> 2. Start a Vite dev server with `--host 127.0.0.1`. With the default host `::`, Vite looks up the network interfaces, the sandbox blocks that lookup, and the start exits 1

## Point 2: "Do not install anything" against a test command that can install

- Kit file and line: `docs/team/qa-engineer.md` line 26 (template line 24), against quack-rl's `AGENTS.md` line 23 (the project's test command, not a kit file)
- Problem: QA must run the test command of `AGENTS.md` as it is (`docs/team/qa-engineer.md` line 14), and must not install anything (line 26). A test command of the form `uv run --with <package> ...` asks uv to add a package for the run, which can mean an install. The kit does not say whether the `AGENTS.md` test command counts as part of the set-up. In quack-rl, pytest is also in the `dev` group of `uv.lock`, so the `--with pytest` request is normally met by the synced environment; the conflict is in the wording, and it bites in a project where the package is not locked. Low; the stage review flagged it only.
- Evidence: https://github.com/Lighfe/quack-rl/issues/322#issuecomment-6800637154 (stage review of #322, finding `docs/team/qa-engineer.md:24`, low)
- Proposed fix: say in the line that the test command of `AGENTS.md` counts as set-up: "Do not install anything beyond what the test command of `AGENTS.md` pulls in. If you need any other tool that is not in the lockfile or the set-up, the criterion fails (undeclared dependency)." The project-side alternative (add the package to a dependency group and drop `--with`) is not an upstream change.

Still applies after 0.2.2: yes

`docs/team/qa-engineer.md` line 26:

> Do not install anything. If you need a tool that is not in the lockfile or the set-up, the criterion fails (undeclared dependency).

`docs/team/qa-engineer.md` line 14 (start of the line):

> 1. The prompt of `scripts/qa-codex` says the run is already under a memory cap: run the full test command yourself, as it is.

The project test command, `AGENTS.md` line 23:

> Test command: uv run --with pytest pytest. Never report tests as passed if no test ran.

## Points for upstream

- Point 1: `docs/team/qa-engineer.md` browser check: merge step 2 into step 1
- Point 2: `docs/team/qa-engineer.md` "Do not install anything": say that the `AGENTS.md` test command counts as set-up
