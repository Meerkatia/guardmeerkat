# Second holdout: frozen 2026-12-25, not run yet

[holdout.md](holdout.md) says its misses may not become scanner rules until a new frozen set exists.
This is that set. No result is here: nothing has been run on it.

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
