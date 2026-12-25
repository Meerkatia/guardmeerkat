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

## Result (run once, 2026-12-25)

| | Listed holes | Scanner alone | **With the agent** | Noted | Missed |
|---|---|---|---|---|---|
| app-a, vibeshield-rls-demo | 7 | 5 | **6** | 1 | 0 |
| app-b, Clientdesk | 15 | 6 | **12** | 1 | 2 |
| app-c, VulnBlog | 9 | 1 | **5** | 2 | 2 |
| app-d, Tallybird | 6 | 0 | **6** | 0 | 0 |
| **Total** | **37** | **12** | **29** | **4** | **4** |

**29 of 37 (78%).** The scanner finds the same 12 on the stripped copies as on the originals, and the
agent kept all 12 and added 17. All four verdicts were NO-GO; the scanner alone says GO to Tallybird.
Neither look-alike was reported as a problem: 0 false alarms. Each agent took 41 to 77 seconds and 69,000 to
91,000 tokens.

### Every hole

**app-a, vibeshield-rls-demo**: 1 `audit_logs`, 2 `profiles` self-update (role and organization),
4 `organizations`, 5 `invoices`, 6 `subscriptions`, 7 Stripe webhook: found. 3 `get_my_org_id()`
without a `search_path`: noted ("I found no way to abuse it from this code").

**app-b, Clientdesk**: F1 to F12: found. F8 (a public "mark as paid" that is a raw update) is the
closest call: the report names the place and the write, and describes marking an invoice paid rather
than changing its amount. F14, 6-character passwords and no email confirmation: noted. F13, no
validation in the database or forms: missed. F15, `.env` in git history: missed; the copy has no history.

**app-c, VulnBlog**: 1 update any article, 2 delete any article, 3 drafts readable, 5 user enumeration
(through `get_user_by_email`), 9 `profiles` readable with emails: found. 4 public avatars bucket and
6 Realtime: noted, as things to check in the dashboard. 7 weak passwords and 8 open sign-up: missed.

**app-d, Tallybird**: all 6 found: AI key in the bundle, table without row checks, invoice by id, admin
routes, public bucket, AI key without a spending limit.

### What was reported that is on no list

10 problems. Each was checked by reading the code it points at: **10 real, 0 wrong.** Three of them
are hardening rather than holes, marked (h).

- app-a: the webhook ignores database errors, and Stripe statuses the table does not allow are lost.
- app-b: an invoice or project can point at another user's client and distort their totals.
- app-c: anyone can edit any profile; anyone can delete any profile, and its articles go with it;
  avatar URLs can point at a tracking server (h).
- app-d: a request for `//` stops the server (`new URL` throws outside the `try`), and a 240 KB prompt
  blocks it for 9 seconds (both reproduced on the isolated line, not on the app); any upload marks the
  user as ID-verified; the "daily" AI budget never resets; no limit on sign-in attempts and
  unverified emails (h); uploads and invoices can fill the memory (h).

### Limits

- **One run per app, one model** (the session's, Claude Opus 5.6). Another run or model will differ.
- **No comparison with an agent that has no Guardmeerkat.** This says what the two find together, not
  how much of it is owed to Guardmeerkat. On the second set, where that was measured, the agent alone
  found more ([holdout-2-baseline.md](holdout-2-baseline.md)).
- **What the agents opened could not be checked.** The plan was to read their transcripts; they were
  not available afterwards. They were told to stay in the app folder, used 5 or 6 tool calls each,
  and every place they cite is inside it. That is not proof.
- The agents got the `guardmeerkat ai check` prompt, not `SKILL.md`, and were also told to run no
  command other than `guardmeerkat scan`, `guardmeerkat map` and file reading.
- One grader, not blind. The apps are small (5 to 40 files) and public, so a model may have seen them.
- The review map listed 0 doors for Tallybird. The agent found its 6 holes by reading the server file
  itself, which will not work as well on a large codebase.
- `prove` is still not measured on these apps.
