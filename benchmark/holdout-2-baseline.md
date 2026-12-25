# Second holdout: the same agent without Guardmeerkat

[holdout-2-agent.md](holdout-2-agent.md) found 66 of 73 holes with an agent that used Guardmeerkat, and says that it is
not known how much of that is owed to Guardmeerkat. This file measures it: the same model on the same
copies, without it. The method below was written and committed **before any of these agents ran**; the result is added in
a later commit, whichever way it goes.

## What is the same

- The six stripped copies, byte for byte (hashed), the model (Claude Opus 5.6), a fresh Claude Code subagent per app,
  one run per app, and the way the prompt is handed over (a file the agent reads first).
- The answer shape, so that both can be graded by the same rules, and the ban on network, running the app and
  leaving the folder.

## What is taken away

The prompt is [`baseline-prompt.txt`](baseline-prompt.txt): a plain request for a security check before launch. It has none of
what Guardmeerkat adds: no scan, no review map, none of the eight questions to ask of every route and database rule, no
rules for evidence, and not its name. It also says to use no skill, because the environment has other
security skills.

So this compares Guardmeerkat as a whole with asking plainly. It does not say which part of Guardmeerkat matters. The answer
shape ("Still open", "Checked and fine", "Not checked") comes from Guardmeerkat and stays, which helps the
baseline a little.

## How it is graded

- The rules of holdout-2-agent.md, unchanged: found, noted, missed; look-alikes; every report that is on no list checked against the code.
- The two results are compared hole by hole: found by both, only with, only without, by neither.
- **What will count as a difference:** each side ran once, so a few holes either way is chance. An advantage is claimed only
  if an exact sign test on the holes that only one side found gives p < 0.05. Otherwise the text says that no
  difference was shown.
- The grader (Claude, for this project) is not blind to which side a report comes from, and knows the 66.
