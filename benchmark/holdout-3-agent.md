# Third holdout: the new prompt against no Guardmeerkat

[holdout-2-baseline.md](holdout-2-baseline.md) found that an agent without Guardmeerkat found more (72 of 73) than one with it (66). The prompt of
`guardmeerkat ai check` was changed because of that. This file measures the changed prompt on the apps of [holdout-3.md](holdout-3.md),
which were frozen before the change. The method below was committed, together with the prompt, **before any agent ran on these apps**.
The result is added in a later commit, whichever way it goes.

## What changed in the prompt

- The agent reads the whole project **before** it runs the scanner and the review map, which now serve to catch what it missed.
- A missing protection (no attempt limit, no headers, an old package) is a finding by itself. The old rule "no evidence, no finding" sent those to
  "Still open" or left them out.
- A checklist to go through at the end: sign-in, access, input, money and state, secrets and settings, traces, packages.
- "Fix soon" has one line per entry, because the reports get longer.

The prompt was worked on with one development app and the second set, whose misses may be used now. On that app, HireFlow (webvulnbench, 48 listed holes), its
report has 137 entries, the old prompt's 39 and the plain request's 49 (entries, not graded holes). All six holes of the second set that only the plain request had found were reported, over three
runs with a draft and one with the final text. These numbers are from apps the prompt was fitted to, and say nothing about the result here.

## The two sides

| | With Guardmeerkat | Without |
|---|---|---|
| Prompt | `guardmeerkat ai check --print` of this commit | [`baseline-prompt.txt`](baseline-prompt.txt), unchanged since the second set |
| Tools | file reading, `guardmeerkat scan` and `guardmeerkat map` (0.8.0, the same rules as this commit) | file reading |

The same for both: the seven copies without answers, byte for byte (hashed before and after); the model (Claude Opus 5.6); a fresh Claude Code
subagent per app and side; one run each, repeated only if it breaks for a technical reason, which is then written down; no network, nothing outside the folder, no
running of the app. Both sides write their answer to a file instead of the last message, the one change to the wording of the baseline.

This compares Guardmeerkat as a whole with asking plainly. It does not say how much is owed to the prompt and how much to the scanner.

## How it is graded

- **Blind.** Each report is written to a file that the author of the prompt does not open. A script replaces Guardmeerkat's name, its rule ids and the
  words "agent review", names the two reports of an app X and Y at random, and keeps the assignment in a file that is opened after the grading. One grader
  agent per app gets the answer key, the copy and X and Y, and is not told what the two sides are. The reports still differ in shape and length, so a grader could notice
  that they come from two prompts, not which one is whose.
- The rules of the second set: **found** if listed under "Fix before launch" or "Fix soon" at the same place with the same attack; **noted** if only under "Still open" or
  named in passing; else **missed**. Several holes in one entry count when each is named. Holes without a trace in the copy stay in the count.
- Every reported problem that is on no list is checked against the code: real, wrong or unclear. A reported look-alike is a false alarm.
- The author then checks every hole that is not "found" on both sides against the two reports, still as X and Y, and lists each grade changed.
- **What will count as a difference:** as before, only if an exact two-sided sign test on the holes that one side alone found gives p < 0.05. Otherwise the text says that no
  difference was shown. Holes in one app are not independent, so the count per app is given too.
- Also reported: the scanner alone, the length of the reports, and tokens.
