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

## Result (run once, 2026-12-25)

**The agent without Guardmeerkat found more: 72 of 73, against 66 with it.**

| | Listed holes | Scanner alone | Agent with Guardmeerkat | **Agent without it** |
|---|---|---|---|---|
| app-1, vibe-playground | 12 | 3 | 10 | **12** |
| app-2, vuln-shop | 5 | 1 | 5 | **5** |
| app-3, ticketdesk-js | 18 | 1 | 17 | **18** |
| app-4, ticketdesk-python | 18 | 1 | 17 | **18** |
| app-5, webapp-pentest-sample-nextjs | 11 | 1 | 10 | **10** |
| app-6, nextjs-rls-security-audit | 9 | 1 | 7 | **9** |
| **Total found** | **73** | **8** | **66** | **72** |
| Noted, not reported as a problem | | | 4 | 0 |
| Missed | | | 3 | 1 |
| Look-alikes reported (of 29) | | 0 | 2 | 3 |
| Tokens, all six apps | | 0 | 519,000 | 431,000 |

Hole by hole: 66 found by both, 0 only with Guardmeerkat, **6 only without**, 1 by neither (app-5 F2, for which the copy
has no evidence). The sign test gives p = 0.031, so by the rule fixed above this counts as a difference, and it is
**against Guardmeerkat**. It is a thin one: two of the six are the same hole in the ticketdesk twins, and counted once the
test gives p = 0.063.

### The six holes

| Hole | With Guardmeerkat | Without |
|---|---|---|
| app-1, 4 no rate limit on login | "Still open": a proxy might limit it | Fix soon |
| app-1, 9 CORS for any origin with credentials | ruled out: sign-in does not use cookies | Fix soon, with the same reservation |
| app-3, 18 `jsonwebtoken` 8.5.1 | named under "Not checked" | Fix soon |
| app-4, 18 PyJWT 2.3.0 | named under "Not checked" | Fix soon |
| app-6, F-08 no security headers | missed | Fix soon |
| app-6, F-09 login time reveals which emails exist | missed | Fix soon, inside the login entry |

None of them is a hole that opens the app by itself. Every hole that does was found by both agents. In four of the six the agent
with Guardmeerkat had seen the place, and set it aside.

A likely reason, not tested: Guardmeerkat's prompt says "no evidence, no finding", sends anything unproven to "Still open",
and asks eight questions about access, money and stored text. That steers away from missing protections, old packages and headers.

### False alarms and other reports

- **3 of 29 look-alikes**, against 2: the same "attach from URL" claim in both twins, and the demo password in ticketdesk-python's
  seed script, which the agent with Guardmeerkat had left under "Still open".
- **32 problems on no list, against 14.** Read against the code: **31 real, 0 wrong, 1 unclear** (whether app-5's read-only role may place
  orders; no rule in the code says). 11 of the 31 are hardening. Among the rest are some the other agent did not report: in ticketdesk-js a
  failing webhook is retried forever and can hold up other customers', and a used webhook cannot be deleted; in vuln-shop a hidden
  product can be found and reviewed.
- All six verdicts were NO-GO on both sides. No file in the copies changed.

### What it says, and what it does not

- **On small apps, with this model, Guardmeerkat's prompt, map and scan did not help the agent find more.** The 66 of 73 is the model's
  work, not Guardmeerkat's.
- What the scanner does is not touched by this: 8 of 73 in under a second per app, without a model or a key, in CI or a hook. That is
  a different use from asking an agent.
- One run per side, one model, the same kind of app. Whether a map or a scan helps on a codebase too large to read whole, with a
  smaller model, or on Supabase apps (the first holdout has no such run) is not known.
- The grader was not blind to the side. All six differences are plain in the reports: the hole is under "Fix soon" in one and not in the other.
- The first change to try is the prompt. As with the scanner rules, it has to be worked out on the development apps and
  measured on a third frozen set, not on this one. (Done: [holdout-3-agent.md](holdout-3-agent.md).)
