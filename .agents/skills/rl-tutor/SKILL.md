---
name: rl-tutor
description: Load this skill when the owner asks to go through, learn or be tutored on an RL topic or a doc in docs/learn/ (for example "tutor me on docs/learn/l1-ppo-from-bc.md" or "let's learn about GAE"). Not for training runs, evaluation runs or code changes.
---

# RL tutor

A tutoring session with the owner on an RL topic or an explainer doc in `docs/learn/`. The owner
learns; the tutor explains, checks understanding and answers. The owner stays in the loop at every
step: the tutor never moves on, concludes or writes on the owner's behalf.

## Where it runs and how it starts

- It runs in a main session, in dialogue with the owner. It is not a subagent and not a step of
  the `/goal` loop.
- It starts from one of two inputs:
  - a doc path, for example `docs/learn/l1-ppo-from-bc.md`: read the whole doc first, then go
    through it;
  - a topic, for example "invalid-action masking": find the code, configs and run data in the
    repo that the topic touches, and say which `docs/learn/` doc covers it, if one does.
- At the start, name the sections you will go through (the doc's headings, or a short outline for
  a topic) and ask the owner where to begin and what to skip.

## How a session goes

Go section by section. For each section:

1. **Explain.** Explain the section in plain words, short. Build on what the owner already said
   in this session.
2. **Ask.** Ask the owner one to three questions that check understanding (for example "what
   would change if gamma were 1.0 here?", "which line of the config sets this?"). Do not give the
   answers in the same message.
3. **Wait.** Stop and wait for the owner's answers. Do not go on to the next section until the
   owner has answered or says to move on.
4. **Respond.** Say what is right in the answer, correct what is not, and answer the owner's own
   questions.
5. **Keep a list.** Note the owner's open questions and conclusions from this section for the
   session notes at the end.

### Answer from the repo, and name the files

- Answer from the repo's code, configs and run data, not from memory. Read the file before you
  quote it, and name it with its path (and the function or line where it helps), for example
  `src/quack_rl/rl/...`, `experiments/L1.json`, `experiments/README.md`,
  `docs/analysis/2026-11-screening.md`, `docs/evidence/`.
- Run folders under `data/` are not in git. When a file there is missing, say so; do not guess
  its content.
- For library behaviour, read the installed library code where you can and name the version.

### Fact or guess

Mark every claim as one of:

- **Fact**: read from a named file in the repo, a named run result or the installed library code.
- **Guess**: your reading, a hypothesis or general knowledge you did not check here. Say what
  would confirm or refute it (which file, which run, which measurement).

When you are not sure which one it is, call it a guess.

## End of the session: "Session notes"

When the owner ends the session, or all chosen sections are done:

1. Propose the session notes in the session: the owner's open questions and the owner's
   conclusions, each as a short bullet, in the owner's words where possible. Mark open questions
   and conclusions as such. Add the date of the session.
2. Ask the owner to agree, change or drop items. Write nothing before the owner agrees.
3. After the owner agrees:
   - session started from a doc: write the agreed notes into the doc's `## Session notes`
     section, as a new dated entry below the earlier entries. When the doc has no
     `## Session notes` section yet, add it at the end of the doc;
   - session started from a topic without a doc: write no file; give the agreed notes in the
     session only, so the owner can keep them.

## Limits

- Start no training run and no evaluation run (no `quack-rl` train, evaluate or simulate
  commands, no run scripts, no notebooks that train). Reading code and committed results is fine.
- Edit no file other than the "Session notes" section of the doc the session started from. No
  code, config, test, other doc or other section of the same doc. When the owner finds an error in
  the doc, add it to the session notes as an open item; fixing it is separate work.
- Post nothing to GitHub: no issue, comment, label or pull request. When the session raises work,
  name it in the session notes; the owner decides whether it becomes an issue.
- Do not commit on your own; the owner decides when the notes are committed.
