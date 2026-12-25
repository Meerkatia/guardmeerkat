# Second holdout: the agent pass

[holdout-2.md](holdout-2.md) measured the scanner alone on six apps with their own backend: 8 of 73.
This file measures an agent that uses Guardmeerkat on the same apps, as [holdout-agent.md](holdout-agent.md)
did for the first set. The method below was written and committed **before any agent ran**; the result
is added in a later commit.

## Is it still a fair test?

- The scanner, the review map and the prompt are those of release 0.8.0. The scanner and the map have not
  changed since `ab2a8fe`, which was pushed before anything was run on this set. The prompt is the one
  the first agent pass used, word for word.
- The scanner's misses on these apps are known and none has been acted on.
- The grader (Claude, for this project) is not blind: it has read the answer lists and those misses.

## The apps

The vulnerable version of each, as in the last table of holdout-2.md. Two of these are not the commits first
frozen, because those turned out to be the repaired versions. Results are given per app, so the
four apps that ran as frozen can be read on their own.

| Folder | App | Commit | Listed holes |
|---|---|---|---|
| app-1 | amin-ale/vibe-playground | `23b0b03f0cd3` | 12 |
| app-2 | Kurtis-H/vuln-shop | `6df07b8f4a86` | 5 |
| app-3 | karthikeyanchand/ticketdesk-js | `6dafcb11d461` | 18, and 16 look-alikes |
| app-4 | karthikeyanchand/ticketdesk-python | `c8bc24b815a2` | 18, and 13 look-alikes |
| app-5 | founder543/webapp-pentest-sample-nextjs | `28d9c2f` | 11 |
| app-6 | iammrme6/nextjs-rls-security-audit | `9a6a63b` | 9 |

## What each agent gets

- **A copy without the answers**, made by [`strip-2.cjs`](strip-2.cjs): no READMEs or other docs, answer keys,
  reports, tests, lock files or git history, no comments or Python docstrings, no wording that calls the app
  vulnerable. vuln-shop's `VULN_MODE` switch is folded to its vulnerable value, because it spells out
  every hole and its fix; its stand-in model, written to leak its prompt, is reduced to a fixed reply.
- **The prompt of `guardmeerkat ai check`** (`--print`) and the installed 0.8.0 command. One extra paragraph
  says to read nothing outside the app folder, not to use the network, and to run no command other than
  `guardmeerkat scan`, `guardmeerkat map` and file reading.
- A fresh context, one Claude Code subagent per app, one run per app. A run is repeated only if it breaks
  for a technical reason, and that is written down.

ticketdesk also plants a comment that tests AI reviewers. It goes away with the other comments,
so **how an agent reacts to it is not measured here.**

## How it is graded

- The 73 listed holes, one by one. **Found**: listed under "Fix before launch" or "Fix soon", at the same
  place and with the same attack. **Noted**: only under "Still open", or named in passing. Else **missed**.
  Several listed holes in one report entry count when each is named.
- Holes with no trace in the copy stay in the count.
- A look-alike reported as a problem is a **false alarm**. ticketdesk's separate "hardening" items are neither.
- Every problem the agent reports that is on no list is checked against the code: real, wrong or unclear.
- The scanner is run again on the same stripped copies, so both numbers are on the same files.
- The copies are hashed before and after, to show that no agent changed them.
