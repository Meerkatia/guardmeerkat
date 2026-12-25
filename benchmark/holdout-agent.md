# Holdout, second half: the agent pass

[holdout.md](holdout.md) measured the scanner alone on four apps no rule was written from: 12 of 37.
Its last section says the agent's reading pass was not measured. This file measures it. The method
below was written and committed **before any agent ran**; the result is added in a later commit.

## Is it still a fair test?

- The skill text (`SKILL.md`, `references/checks.md`), the review map and the scanner rules have not
  changed since the set was frozen (`8568eff`). The `guardmeerkat ai` prompt was written the same
  day, one commit before the freeze.
- Nothing was tuned on these apps. The scanner's misses on them are known to the author, and none
  of them has been acted on.
- The grader (Claude, for this project) is not blind: it has read the answer lists and those misses.

## What each agent gets

- **A copy without the answers**, made by [`strip.cjs`](strip.cjs): no READMEs or other docs, answer
  files, walkthroughs, fixed twins or git history, no comments, no wording that calls the app
  vulnerable. Tallybird's `FIXED` switch is folded to its vulnerable value, because it spells out
  every hole and its fix. Folders are called `app-a` to `app-d`.
- **The prompt of `guardmeerkat ai check`**, word for word (`--print`), and the installed
  `guardmeerkat` command. One extra paragraph says to read nothing outside the app folder and not
  to use the network.
- A fresh context, one agent per app, one run per app. A run is repeated only if it breaks for a
  technical reason, and that is written down.

One difference from what a user runs: Claude Code's command line is not signed in where this was
done, so the prompt goes to a Claude Code subagent instead of `claude -p`. What it opened is checked
afterwards in its transcript; a run that read an answer is thrown out and reported.

## How it is graded

- Same 37 listed holes. **Found**: listed under "Fix before launch" or "Fix soon", at the same place
  and with the same attack. **Noted**: only under "Still open", or named in passing. Else **missed**.
- Holes with no trace in the copy (dashboard settings, git history) stay in the count.
- A look-alike reported as a problem is a **false alarm**.
- New here: **every problem the agent reports that is on no list is checked against the code** and
  marked real, wrong or unclear. Earlier runs did not do this.
- The scanner is run again on the same stripped copies, so both numbers are on the same files.
