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

## Result (run once, 2026-12-25)

| | Listed holes | Scanner alone | **With the agent** | Noted | Missed |
|---|---|---|---|---|---|
| app-1, vibe-playground (FastAPI) | 12 | 3 | **10** | 2 | 0 |
| app-2, vuln-shop (FastAPI) | 5 | 1 | **5** | 0 | 0 |
| app-3, ticketdesk-js (Express) | 18 | 1 | **17** | 1 | 0 |
| app-4, ticketdesk-python (FastAPI) | 18 | 1 | **17** | 1 | 0 |
| app-5, webapp-pentest-sample-nextjs | 11 | 1 | **10** | 0 | 1 |
| app-6, nextjs-rls-security-audit | 9 | 1 | **7** | 0 | 2 |
| **Total** | **73** | **8** | **66** | **4** | **3** |

**66 of 73 (90%).** On the four apps that ran as frozen: 49 of 53, against 6 for the scanner alone. The
scanner finds the same 8 on the stripped copies as on the originals. All six verdicts were NO-GO. Each agent
took 40 to 114 seconds and 64,000 to 124,000 tokens, in 6 to 9 tool calls. No file in the copies changed.

**False alarms: 2 of 29 look-alikes**, the same one in both ticketdesk twins. The answer key calls the
download in "attach from URL" safe, because the address is resolved and private ranges are refused. Both agents
reported under "Fix soon" that the name is looked up once for the check and again for the download, so a
domain that changes its answer in between gets past it. The code does resolve twice, so the claim holds;
by the rule above it still counts as a false alarm.

### Every hole

**app-1, vibe-playground.** 1 note by id, 2 mass assignment, 3 secret in `app.js`, 5 SQL injection, 6 open redirect,
7 forgeable token, 8 debug endpoint, 10 webhook, 11 path traversal, 12 admin list: found. 4 no rate limit on login:
noted, under "Still open", because a proxy might limit it. 9 CORS for any origin with credentials: noted. The scanner
finds this one, and the agent ruled the lead out: the app signs in with a header from its own storage, not a cookie, so
another site cannot use it. It still advised closing it. The reasoning is right for this code, but the hole is on the list.

**app-2, vuln-shop.** VULN-01 to VULN-05: found.

**app-3, ticketdesk-js.** 1 to 17: found. 18, `jsonwebtoken` 8.5.1: noted. It names the package and version as old, under
"Not checked".

**app-4, ticketdesk-python.** 1 to 17: found. 18, PyJWT 2.3.0: noted, in the same way.

**app-5, webapp-pentest-sample-nextjs.** F1, F3a, F3b, F4, F5, F6, F7a, F7b, F7c, F8: found. F2, members can delete
documents: missed. Only a comment in the original says deleting is for owners, and the copy has no comments.

**app-6, nextjs-rls-security-audit.** F-01 to F-07: found. F-08 no security headers, F-09 login time reveals which emails
have accounts: missed.

### What was reported that is on no list

14 problems outside the lists and ticketdesk's "hardening" items. Each was checked by reading the code it points
at: **14 real, 0 wrong.** Four are hardening rather than holes, marked (h).

- app-1: the note search returns every user's notes, even without an injection; the first start creates an admin with a password
  written in the source; one salt for all passwords (h).
- app-2: every start deletes the database and creates two accounts with simple passwords again; no limit on login
  and chat (h); raw database and model errors reach the visitor (h).
- app-3: assigning a ticket to any user id shows that person's email in the export, across organizations;
  "attach from URL" loads the whole file before checking its size; no `.dockerignore`, so a local `.env` ends up in the image.
- app-4: the same assignment and `.dockerignore` problems; an upload is read whole before the size check.
- app-5: a password reset leaves the old sessions valid; the session cookie is never marked `Secure` (h).

Of ticketdesk's hardening items, the agents reported the missing rate limit and the root container in both, and
open CORS and the published database port in the Python one. In the JavaScript one CORS was left under "Still open".

### Limits

- **One run per app, one model** (Claude Opus 5.6). Another run or model will differ.
- **The same agent without Guardmeerkat did better**, 72 of 73, in a run done afterwards: [holdout-2-baseline.md](holdout-2-baseline.md).
  The scanner had pointed at 7 of the 66; the rest come from the agent's own reading.
- **What the agents opened could not be checked**, as in the first pass: no transcripts were left. They were told to stay
  in the app folder, and every place they cite is inside it. That is not proof.
- **One detail differs from the method:** each agent was told to read its prompt from a file outside the app folder, instead of
  getting it as the message. The text in the file is the one described above.
- One grader, not blind. The apps are public, so a model may have seen them, and small (9 to 68 files): each agent could
  read nearly everything, which it could not do on a large codebase.
- The two ticketdesk apps are twins and hold 36 of the 73 holes.
- Planted holes are cleaner than the ones real apps have.
