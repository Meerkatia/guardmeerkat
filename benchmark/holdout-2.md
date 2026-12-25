# Second holdout: frozen before it was run, run once on 2026-12-25

[holdout.md](holdout.md) says its misses may not become scanner rules until a new frozen set exists.
This is that set. Everything down to "Rules" was committed (`67dfdfd`) before anything was run on it. The result is below.

The first set was Supabase apps plus one hand-written server, and the scanner found 0 of 6 on the
server. This one covers that gap: apps with their own backend on Next.js, Express or FastAPI.

## How it was chosen

1. GitHub repository searches on 2026-12-25 for intentionally vulnerable apps created since March
   2025 (21 phrases, names and descriptions only) returned 406 repositories.
2. Kept: a small product with users and data of its own, that publishes which holes it has. Left out
   by description: scanner fixtures, CVE demos, command-injection labs, mobile, PHP, Flask and Django
   apps, forks of NodeGoat and Juice Shop, and every Supabase app (the earlier rules were tuned on that kind).
   This step was a judgement, not a formula.
3. Of 16 cloned, 6 were dropped: four without a list that can be graded (`57blocks/ai-security-audit-demo`,
   `Lajij/kestrel-bank`, `Thuo23/istbank-banking-app-main`, `getdebug-ai/cst-nextjs-chat`), one whose
   hole titles were seen while checking (`mahziyarng98/nextjs-pentest-lab`, usable for development),
   and one counted with its twin (ticketdesk, JavaScript and Python, is one unit).
4. The 10 units were sorted by SHA-256 of `0f73f00` (the commit of the previous result) plus the
   repository name. The first 5 are the holdout, the rest are for development.

| Holdout: do not open | Commit |
|---|---|
| founder543/webapp-pentest-sample-nextjs | `fd940dc0e85a` |
| amin-ale/vibe-playground | `23b0b03f0cd3` |
| Kurtis-H/vuln-shop | `6df07b8f4a86` |
| karthikeyanchand/ticketdesk-js | `6dafcb11d461` |
| karthikeyanchand/ticketdesk-python | `c8bc24b815a2` |
| iammrme6/nextjs-rls-security-audit | `9c8f43634844` |

| Development: rules may be written from these | Commit |
|---|---|
| fraktalcyber/webvulnbench | `bdb1fb6b017b` |
| YoussefE0X1/shopease-security-training | `2aae786e80cf` |
| funkapu/sentinel-demo | `c16a49881503` |
| buildwithdesi/vibeaudit-2-demo-app | `90357d5dbbab` |
| NirvikAILabs/pantry-lab-node | `56a6bf3aecbe` |

The four apps of the first holdout are development apps from now on, and the first holdout's numbers stay as they are.

## Rules

- **Nobody writing rules opens a holdout app before the run.** So far only their one-line GitHub
  descriptions, file counts and the number of entries in their lists were looked at.
- The run happens once, when the new rules are finished: the 0.7.0 scanner and the new one on the same
  files, graded as in [holdout.md](holdout.md). Results are given per app as well as in total.
- A new rule also has to pass the 400 public repositories of [NOTES.md](NOTES.md) without raising the
  share of wrong NO-GOs. Finding more by shouting more does not count.
- There is no Supabase app here, so fixes for Supabase misses (always-true conditions, storage
  policies, `config.toml` sign-in settings) are not measured by this set, and will be reported as such.

## Result (run once, 2026-12-25)

`scan.py APP --history` with the scanner of release 0.7.0 and with the new rules at commit `ab2a8fe`,
pushed before the run. Every scan took under a second.

**A mistake in the freeze first.** Two of the six commits are the *repaired* state of the app: founder543's
and iammrme6's repositories plant the holes in an early commit and fix them one by one. That was only
visible after opening them. So on the frozen commits those two apps hold one listed hole between them (a
missing header), and they say nothing about finding. Both repositories mark the vulnerable commit
themselves ("Baseline", tag `vulnerable-baseline`), so the same two scanners, unchanged, were also run
once on those. The two parts are kept apart: only the first is what was promised.

| | Listed holes | 0.7.0 found | New rules found | Verdict, 0.7.0 | Verdict, new |
|---|---|---|---|---|---|
| vibe-playground (FastAPI) | 12 | 1 | 3 | CHECK | CHECK |
| vuln-shop (FastAPI) | 5 | 0 | 1 | GO | CHECK |
| ticketdesk-js (Express) | 18 | 1 | 1 | NO-GO | NO-GO |
| ticketdesk-python (FastAPI) | 18 | 1 | 1 | CHECK | CHECK |
| webapp-pentest-sample-nextjs, repaired | 0 | | | GO | GO |
| nextjs-rls-security-audit, repaired | 1 | 0 | 0 | GO | GO |
| **As frozen** | **54** | **3** | **6** | | |
| webapp-pentest-sample-nextjs at `28d9c2f` | 11 | 0 | 1 | GO | CHECK |
| nextjs-rls-security-audit at `9a6a63b` | 9 | 1 | 1 | NO-GO | NO-GO |
| **All vulnerable versions** (the missing header counted once) | **73** | **4** | **8** | | |

**8 of 73 (11%), up from 4 (5%).** The new rules doubled a small number. On apps that write their own
backend the scanner alone still misses nine holes out of ten, so a GO there means very little by itself.
An agent using Guardmeerkat found 66 of the 73 in a later run ([holdout-2-agent.md](holdout-2-agent.md)), and the same agent without it 72 ([holdout-2-baseline.md](holdout-2-baseline.md)).

**False alarms.** ticketdesk lists 29 look-alikes (16 and 13): none drew a lead. The two repaired apps
drew no lead either. One lead that both versions give is wrong: PF011 at `app/main.py:145` of
vibe-playground, where the column names come from a fixed list. Of the 5 leads of medium or higher that the new rules
added, 4 name a listed hole and 1 is half right (below).

### Every hole

**vibe-playground** (`23b0b03f0cd3`)
1. Read any note by id: found by the new rules, PF029 high (`app/main.py:116`).
2. Mass assignment: missed. The PF011 lead on the same line is about SQL, a different problem.
3. Secret in `app/static/app.js`: missed.
4. No rate limit on login: missed.
5. SQL injection in the search: missed. The text is built with Python's `%`.
6. Open redirect: missed.
7. Forgeable session token: missed.
8. Debug endpoint: missed.
9. CORS for any origin with credentials: found by both, PF010 high.
10. Webhook without a check: missed.
11. Path traversal: found by the new rules, PF034 high (`:169`).
12. `GET /api/admin/users` with no check at all: missed.

**vuln-shop** (`6df07b8f4a86`)
- VULN-01 SQL injection in the product search: found by the new rules, PF011 high (`app/main.py:83`).
- VULN-02 order by id: missed. The owner check is there, but only runs in the app's "secure" mode.
- VULN-03 stored XSS, VULN-04 hardcoded JWT secret, VULN-05 prompt injection: missed.

**ticketdesk-js** (`6dafcb11d461`)
- 14 fallback JWT secret: found by both, PF014 high (`src/config.ts:11`).
- 1 to 13 and 15 to 18: missed. The new rules add PF029 on `POST /tickets/:id/attachments`. Staff of
  another organization can indeed do that (hole 1, in a service two calls away), but the lead says "any
  signed-in user" and customers are checked, so it is not counted. By the app's own scoring (file and
  CWE) it would have counted for hole 2.
- PF010 (CORS) is on the app's separate "hardening" list, so it is not counted here or in the Python twin.

**ticketdesk-python** (`c8bc24b815a2`)
- 5 download token accepted without its signature: found by both, PF021 high (`ticketdesk/security.py:62`).
- 1 to 4 and 6 to 18: missed.

**webapp-pentest-sample-nextjs** at `28d9c2f`
- F3b amount taken from the request: found by the new rules, PF026 high (`app/api/checkout/orders/[id]/pay/route.js:11`).
- F1 documents readable across tenants (`using (true)`): noted by both, PF005 low.
- F2, F3a, F4, F5, F6, F7a, F7b, F7c, F8: missed.

**nextjs-rls-security-audit** at `9a6a63b`
- F-01 service key in the browser bundle: found by both, PF002 critical.
- F-03 note by id: noted by the new rules, PF029 low (the app has no sign-up, so "any signed-in user" is read as staff).
- F-02, F-04 to F-09: missed. F-08 (headers) is the one still open in the repaired version.

### What it says

- All four new finds are holes visible in one handler: a row by id, SQL text, a file path, a price. Other
  holes of the same kind were missed, and behind a service layer, as in ticketdesk, nothing new was found.
- Much of what these lists contain is outside what the scanner looks for at all: reset tokens, rate limits,
  template injection, CSV formulas, dependency versions, TLS settings, logging.
- As with the first set, none of these misses may become a rule until a third set is frozen.
- One grader (Claude, for this project), reading each app's own list.

### The check on public code

The plan said "the 400 public repositories of NOTES.md". The list of those 400 was not kept, so four new
random samples were drawn instead: [NOTES.md, run 9](NOTES.md#run-9-2026-12-25-routes-of-ordinary-servers-on-1192-random-repositories).
