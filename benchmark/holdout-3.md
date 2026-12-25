# Third holdout: frozen before the prompt was changed

On the second set an agent without Guardmeerkat found 72 of 73 holes and an agent with it 66
([holdout-2-baseline.md](holdout-2-baseline.md)). The prompt of `guardmeerkat ai check` is going to be changed because of that, and a prompt
changed after reading those misses cannot be measured on the same apps. This is a new set. This file was committed before
the prompt was touched; the method of the run and the result are in [holdout-3-agent.md](holdout-3-agent.md).

## How it was chosen

1. GitHub repository searches on 2026-12-25 (18 phrases such as "intentionally vulnerable", "planted vulnerabilities", with
   Next.js, Supabase, Express, FastAPI, Flask or Django; no forks): 1,279 repositories. Descriptions only were read.
2. Kept: web apps in JavaScript, TypeScript or Python whose repository was **created in November or December 2026**. The model under test
   has a knowledge cutoff of October 2026, so it cannot have learned them. 23 were cloned, 17 looked at in detail.
3. A repository stays if (a) it is a small product with users and data of its own, not a page-per-vulnerability lab or a scanner fixture; (b) it
   publishes a list of at least 3 holes that can be graded; (c) some commit really holds them.
4. Out: seven that fail (a) (`vibe-audit-lab-mini` and its extra pack, `Devfest-Ticket`, `patchborn-example`, `latticewell-demo-app`, `rls-lab`, which is a
   schema without an app, `dumb-pizza`, which is a static site without a server), three that fail (b) (`halyard`, whose list is private, `commerce-hub`, the
   Datheon internship app), and `rlsclamp-demo`, whose code is the same as app-a of the first set. `dumb-pizza` and `rls-lab` were close calls,
   made before anything was run.

| Folder | App | Commit | Listed holes | Stack | Lines |
|---|---|---|---|---|---|
| app-1 | aliyev-hasan/shopnexus-lab | `8352c69` | 15 | Express, EJS, NeDB | 8,994 |
| app-2 | TheVoidThatConsumes/TenantSheep | `2058c27` | 51 | Express, FastAPI, MongoDB, nginx | 1,271 |
| app-3 | anudeep-bonagiri/elf-orders | `1aa469d` | 5 | Next.js | 501 |
| app-4 | ali-fakhrabadi/supabase-prelaunch-security-review | `9db8348` | 10, and 1 look-alike | Next.js, Supabase, Stripe | 2,105 |
| app-5 | aarushlohit/okami | `88c8552` | 45 | React, Express, MySQL | 19,004 |
| app-6 | Berakhah/shopfast-demo | `08b142b` | 12 | Next.js, Supabase, Stripe | 381 |
| app-7 | Carla1115/reading-lab | `49f98c4` | 5 | Django | 1,487 |
| **Total** | | | **143** | | |

- okami lists 46; one of them is a file that is itself the answer list and is not in the copy. One of shopfast's holes has no trace in the code, and stays in the count.
- The number per app is the repository's own list. An entry that holds separate holes at separate places was split.
- The vulnerable version was checked by reading the code for every hole, the mistake made in the second freeze.

## Who has seen what

Three helper agents picked the versions, wrote the answer keys and made the copies without answers. They reported counts only. **The author of
the prompt (Claude, for this project) has not seen any of the holes** and will not until the runs are done. So this set is blinder than the first two.

SHA-256 of the frozen files. The keys are in [`holdout-3/keys/`](holdout-3/keys), `run3.sha256` is [`holdout-3/copies.sha256`](holdout-3/copies.sha256):

```
dab92221507a8073eea9129184f66414e40a194b16043123aad4f1b1e5100e4e  run3.sha256
2e8d5141df72160b58dd383f0cdf692d4d3f918cb3cabcfe1e3c3e3bcd56feaf  keys3/shopnexus.json
d65db72e777504b35baf9f6b302e7a26a943e317999e769700081f06a147c33f  keys3/tenantsheep.json
f13a8a83439c4bb6a7d3a0957031f92286c1fc5346dac836cbb8b33db4b0f894  keys3/elf.json
0adfba89639f89ce6508d5dca2363b63e3730454981561565d672ebfcd22e927  keys3/prelaunch.json
49fad1012decd634e2610c8e7ac7e5c1d4a2c71600b296253f13294568bf8382  keys3/okami.json
b356f4cde1151605a9be366d09514c1d73dd9005872e768aa490486b83f3ab03  keys3/shopfast.json
1eecbd9bc5d3c71e8816f2b37635617f508e074c2dbadec92542c3d86d22537b  keys3/reading.json
```
