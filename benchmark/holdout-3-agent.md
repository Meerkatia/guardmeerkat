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

## Result (run once, 2026-12-25)

**With the new prompt the agent found more: 137 of 143, against 122 without Guardmeerkat.**

| | Listed holes | Scanner alone | **Agent with Guardmeerkat** | Agent without it |
|---|---|---|---|---|
| app-1, shopnexus | 15 | 1 | **15** | 14 |
| app-2, tenantsheep | 51 | 7 | **49** | 46 |
| app-3, elf-orders | 5 | 1 | **5** | 5 |
| app-4, prelaunch | 10 | 6 | **10** | 10 |
| app-5, okami | 45 | 4 | **43** | 32 |
| app-6, shopfast | 12 | 10 | **11** | 11 |
| app-7, reading-lab | 5 | 0 | **4** | 4 |
| **Total found** | **143** | **29** | **137** | **122** |
| Noted, not reported as a problem | | | 2 | 6 |
| Missed | | | 4 | 15 |
| Look-alikes reported (of 1) | | 0 | 0 | 0 |
| Words, all seven reports | | | 16,300 | 11,200 |
| Tokens, all seven apps | | 0 | 944,000 | 882,000 |

Hole by hole: 122 found by both, **15 only with Guardmeerkat**, 0 only without, 6 by neither. The sign test gives p = 0.00006, so by the rule fixed
above this counts as a difference, in favour of Guardmeerkat.

**11 of the 15 come from one app**, okami. Three of the seven apps show a difference and four show none. The holes of one app are
not independent, so the p-value looks stronger than the evidence is.

### The 15 holes

| App | Hole | Without Guardmeerkat |
|---|---|---|
| shopnexus | H12 receipt links built from the Host header | missed |
| tenantsheep | D9b CDN links for any file | "Still open" |
| tenantsheep | I1b proxy passes on a host name the visitor chose | named in passing |
| tenantsheep | I5 CDN cache does not look at who asks | "Still open" |
| okami | REC-07 no HTTPS | "Still open" |
| okami | AUTH-05 no login limit per account | only in the fix of another entry |
| okami | AUTH-06 weak password rule | missed |
| okami | LEAK-01 leaderboard shows e-mails and roles | missed |
| okami | XSS-01, XSS-03 script text saved in ticket descriptions and messages | missed |
| okami | AI-01, AI-02, AI-04 AI instructions and confirmations anyone can set | ruled out: these routes call no real model |
| okami | UPL-01 `../` kept in the upload's storage key | ruled out: no file is written today |
| okami | API-01 activity history accepts any record | missed |

Most are lesser holes, or doors that lead nowhere yet. The ones that open an app (injection, forged tokens, admin routes, other people's rows, prices
from the browser) were found by both agents. In the second set the agent with Guardmeerkat set such things aside; here it was the other one.

By neither: a request-smuggling setting and fields a search returns without need (tenantsheep), a reflected prompt and a loopback exception in the rate limit (okami), a
key that is only in git history (shopfast, no trace in the copy), and notes stored unencrypted (reading-lab, noted with Guardmeerkat).

### The price: longer reports

- With Guardmeerkat the seven reports have **337 entries, without it 133**. "Fix before launch" has 130 against 86, "Fix soon" 207 against 47.
- On no list: 187 entries against 40. The graders checked each against the code: **186 real and 1 unclear**, against 40 real. None was judged wrong. 95 of the 186 are hardening, against 7. That
  not one was judged wrong is a kind verdict. The author read 20 of the 227 and the code of five of those, and changed none.
- Every app here is broken on purpose. How long the report gets on a decent app, and whether it then says NO-GO too easily, was not measured.

### The grading

- **The blinding was weaker than planned.** The draw made Guardmeerkat's report X in all seven apps (1 chance in 64 for some such streak), and the author opened the assignment while checking disputed grades, before
  that check was finished. So a second grader per app, new and with the names swapped, graded all 143 holes again. It gave 137 against 123. The two graders
  agree on 282 of 286 grades; the four that differ are all on the side without Guardmeerkat (shopnexus E2, tenantsheep I1b, okami AUTH-05 and XSS-01). Taking every one of them in its favour makes 137 against 124, 13 to 0, p = 0.0002.
- The author changed no grade. The numbers above are the first grader's.
- The graders are the same model as the agents. The scanner's count was made by the author, by rule and place, and is not blind.
- No file in the copies changed. All 14 verdicts were NO-GO. No run had to be repeated.

### What it says, and what it does not

- The changed prompt turned the result round: on the second set Guardmeerkat made this model find less, on these apps it found more. The sets are different, and the old prompt was
  not run on this one, so the size of the improvement is not known.
- It does not show that the scanner or the map added anything. A long checklist without them might do as well.
- It is about `guardmeerkat ai check`. The skill used inside a chat has its own guide, which has not been changed.
- One run per side, one model, small apps that are vulnerable on purpose.

Everything needed to check this is in [`holdout-3/`](holdout-3): the answer keys (same hashes as frozen), what was removed from the copies
([`strip-3.cjs`](strip-3.cjs) makes them again), the 14 reports as written, and every grade of both graders.
