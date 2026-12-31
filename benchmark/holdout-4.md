# Fourth holdout: the 1.0.0 scanner alone, on 11 apps it had not seen

Measured on 2026-12-30 while 1.0.0 was being written. Only the scanner was run: no agent, no `deps`, no live check.
Two rounds. In each the scanner was committed or copied and hashed first, then run once next to 0.9.0 on the same files,
and only then were the lists of planted holes opened. The misses of each round were used to write rules afterwards, so
**neither number is the number of the released version, and no unseen number for the released version exists yet.**

| | Listed holes | 0.9.0 | New scanner, unseen | Released version, after reading the answers |
|---|---|---|---|---|
| Round 1: 6 small products | 56 | 5 | **10** | not regraded in full, see below |
| Round 2: 5 scanner fixtures and training labs | 145 | 8 | **12** | 28 |

Read it as: on its own the scanner still finds roughly one planted hole in six on a small product, and fewer in a lab. Most of
the finding is still the work of the agent that reads the code ([holdout-3-agent.md](holdout-3-agent.md)).

## Round 1

Scanner at commit `2d1503b`. Small products with users and data of their own that publish at least three holes.

| App | Commit | Listed | 0.9.0 | New |
|---|---|---|---|---|
| Horlarmeday/multi-tenant-invoicing-vulnerable (NestJS) | `226490d` | 6 | 1 | 2 |
| iongie/deplura-vulnlab (NestJS, Angular) | `61cca9e` | 16 | 2 | 5 |
| schentuna/breach-please, cafe-app (Next.js, Supabase) | `c7b6376` | 12 | 1 | 2 |
| schentuna/breach-please, support-bot (AI tools) | `c7b6376` | 4 | 0 | 0 |
| engineers-hub-ltd-in-house-project/vulnerable-order-app, stage 1 (Flask) | `318b172` | 3 | 1 | 1 |
| karaniron08/nimbusnotes-security-lab (Workers) | `bbadd94` | 15 | 0 | 0 |

One of the ten is reported as a low note. GoldenYZa22/VulnLend was run and left out, because its answers are not published.

Rules written from the misses: PF051, PF050, PF045 with a tenant in the request, PF044 for webhooks an app makes itself, PF047 for tools
in a `switch`, PF026 for the price of each line, dynamic SQL in database functions, keys in code. With them the scanner now names holes it
missed in five of the six apps, for example the unsigned payment webhook, the price of each line and the refund tool. It still finds nothing in nimbusnotes.

## Round 2

Scanner at commit `38fb53f`. The apps left in the search results were mostly not small products: a static site, a one-file scanner fixture, a
capture-the-flag server with the safe and the unsafe path in the same function, and a lab with 56 variants of one kind of hole (MongoDB
injection). The earlier holdouts left such apps out, so this round cannot be compared with them.

| App | Commit | Listed | 0.9.0 | New | After |
|---|---|---|---|---|---|
| halfabillion/repo-medic-demo-shop (one file) | `08e4c9c` | 8 | 0 | 0 | 3 |
| DwaarAI/acme-checkout-api (Flask, Docker, Actions) | `03c6b3d` | 8 | 2 | 4 | 6 |
| antihackers-ai/dumb-pizza (static site) | `18f5451` | 31 | 3 | 3 | 3 |
| Panxio/synergyslop-ctf (NestJS) | `9dce051` | 20 | 0 | 0 | 0 |
| zazzcode/vuln-nextjs (Next.js, MongoDB) | `aeae20a` | 78 | 3 | 5 | 16 |

Six more were run and could not be graded, because the repository says it is vulnerable without a list: `1talentafrica/gather`, `zazzcode/VCX-nestjs`,
`hudcho/Vulnerable_HR_App`, `djsbalakrishnan/leadloop-vuln-demo`, `abaidullah-sideline/commerce-hub-intentionally-vulnerable`,
`Afrika-Vuln-Lab/js-web-nextjs-vulnerable-app`. acme-checkout lists kinds and not places; it was split into 8 by reading the files.

- Six holes of the Next.js lab sit in files with `vulnerable` in their path. The scanner skips such paths on purpose, because in
  ordinary projects they are test material. They stay in the count as misses.
- The lab pairs each hole with a safe twin. The new scanner raised no alarm on the twins. The released version raises one, on a cookie header
  that is replaced a line later.
- Rules written from the misses: PF052, PF053, PF054, server-rendered pages of the `pages/` folder, unpacking request data with `yaml` or `pickle`, IC013.

## Limits

One run per app, which for a scanner is exact: the same files give the same answer. Graded by the maker by reading code. The apps were found with
GitHub searches on 2026-12-30 (about 400 repositories, descriptions read), and choosing among them was a judgement. No agent was run
on these apps, so nothing here says how the agent does with 1.0.0.
