# Kit report: guard G1 counts a SendMessage to a running agent as a second launch

Source issue: https://github.com/Lighfe/quack-rl/issues/227
Found in: stage #208, on #206, https://github.com/Lighfe/quack-rl/issues/208#issuecomment-6414507975
Checked against: the hook files of the installed agent-graph-kit plugin, version 0.2.2. Paths are relative to the plugin root. The hooks are not copied into quack-rl.

Result: the one point remains for upstream.

## Point 1: a `SendMessage` continuation gets a receipt, and two receipts without a result count as two misses

- Hook files and lines: `hooks/guard.py` line 691 (`_classify_send` marks a `SendMessage` as `continued=True`), `hooks/guard.py` lines 1033-1034 (`decide` posts a launch receipt for every allowed call except a close, so also for a continuation), `hooks/issue_state.py` line 463 (the receipt of a continuation is `## Launch: <role> (continued, round <n>)`), `hooks/issue_state.py` lines 421-423 (`two_misses` counts any two newest receipts of the same role without a result) and `hooks/issue_state.py` lines 611-612 (G1 denies the call after two misses)
- Problem: the guard cannot tell a finished agent from one that still runs. A receipt without a result counts as a miss, also while its agent is still working. On #206 the owner sent feedback to the running frontend engineer. The first `SendMessage` passed and got its own receipt (`continued, round 2`). Now the two newest receipts were both engineer receipts without a result, so the second `SendMessage` was denied with "the last 2 launches of engineer ended without a result", although the engineer was still running. It posted `## Engineer: DONE` later.
- Evidence: https://github.com/Lighfe/quack-rl/issues/208#issuecomment-6414507975 (stage review of #208, the deny on #206), filed as https://github.com/Lighfe/quack-rl/issues/227
- Proposed fix: count only `Agent` launches (receipts of the form `(attempt <n>)`) toward "launches without a result". A `(continued, round <n>)` receipt then neither makes a miss nor ends a miss window. An alternative is to post no receipt for a `SendMessage` at all, but the receipt is useful as a record of the continuation. Add a hook test: after one `Agent` launch of the engineer without a result, two `SendMessage` calls to it are both allowed, and two `Agent` launches without a result are still denied.

Still applies after 0.2.2: yes

`hooks/guard.py` line 691 (version 0.2.2):

```python
    return Call(role=role, agent=to, issue=number, continued=True)
```

`hooks/guard.py` lines 1033-1034 (version 0.2.2):

```python
        if call.role != "close":
            post_comment(call.issue, issue_state.launch_comment(
```

`hooks/issue_state.py` line 463 (version 0.2.2):

```python
    kind = f"continued, round {attempt}" if call.continued else f"attempt {attempt}"
```

`hooks/issue_state.py` lines 421-423 (version 0.2.2):

```python
    older, newer = receipts[-2:]
    return (_launch_role(lines[older]) == _launch_role(lines[newer])
            and _is_miss(lines, older) and _is_miss(lines, newer))
```

`hooks/issue_state.py` lines 611-612 (version 0.2.2):

```python
        if two_misses(iss):
            return _two_misses_message(iss, lines, j)
```

## Points for upstream

- Point 1: `hooks/issue_state.py` miss counting (and the receipt of `hooks/guard.py`): a continuation of a running agent is not a second launch
