# Fifth holdout: the agent with 1.0.0, three runs per app

Earlier agent measurements ran once per app, so they could not say what an agent finds every time and what it finds by luck. This one repeats.
It also looks for the kinds of holes the reading step still misses, changes the questions because of them, and measures the change on apps that were
frozen before it. This file was committed **before any agent ran on these apps**. Results are added in later commits, whichever way they go.

## How the apps were chosen

1. GitHub repository searches on 2026-12-31 (about 600 repositories created since 2026-10-25). Descriptions only were read; everything used in
   holdouts 1 to 4 was left out. The model under test has a knowledge cutoff of October 2026, and all eight apps are from November or December 2026.
2. 24 were cloned. Left out by the author from the description, date, author and size alone: apps already used, under 400 or over 7,000 lines, older than November,
   and the second app of one author. Eleven went to helper agents, who applied the rules of [holdout-3.md](holdout-3.md): a small product with users and data
   of its own, a published list of at least 3 gradable holes, each one really in the code.
3. Three fell out: two publish no list, and one keeps its list private. Eight stay.
4. Split without a choice: sorted by the first digits of SHA-256("07fea81 OWNER/REPO"), first four to set A, last four to set B.

| Folder | App | Commit | Listed holes | Look-alikes | Stack |
|---|---|---|---|---|---|
| a1 | Husseinbaashen94/playwright-acl-security-testing | `00a35a9` | 19 | 5 | Express |
| a2 | iamasters-academy/reserva-ya-practicas | `e7cc9fe` | 12 | 4 | Next.js, Supabase, Stripe |
| a3 | ArifinLabs/checkout-api-review | `e1db7ad` | 9 | 3 | Fastify, PostgreSQL |
| a4 | iammrme6/ai-app-rescue | `540b0bb` | 13 | 3 | Express, PostgreSQL |
| **Set A** | | | **53** | 15 | |
| b1 | BlCYCLE/orbitdesk-vuln-lab | `7c94405` | 4 | 3 | Flask, GraphQL |
| b2 | CraigDonkin/PigeonMail | `29af245` | 4 | 2 | Express, PostgreSQL, MongoDB |
| b3 | aghs8055/meridian | `e17e97a` | 17 | 25 | FastAPI |
| b4 | flp413/leaky-ledger | `a5a371d` | 18 | 0 | Django REST Framework |
| **Set B** | | | **43** | 30 | |

- checkout-api-review marks one of its ten entries as informational. It is graded but not counted.
- PigeonMail publishes only part of its list, so its 4 are a lower bound.
- meridian and leaky-ledger were written to try detection tools on. Each is one coherent product, so they stay; it was a close call.
- Two of the eleven belong to authors who made several such apps; only one app per author was sent.

The helpers wrote the answer keys and the copies without answers and reported counts only. The author of the prompt (Claude, for this project) has not seen
any hole. The keys of set A are opened after its runs; the keys of set B stay closed until its runs are done.

## The runs

- **Set A**: `guardmeerkat ai check --print` of 1.0.0 (`07fea81`), three fresh Claude Code subagents per app (Claude Opus 5.6), 12 runs. No network, nothing outside
  the folder except the two Guardmeerkat scripts, no running of the app. The report goes to a file. A run is repeated only if it breaks for a technical reason, which is then written down.
- The misses of set A may be used to change the prompt. Set A is a development set from then on.
- **Set B**: the 1.0.0 prompt and scripts against the changed ones, three runs each per app, 24 runs. The changed version is committed before the first of them.

## Grading

- The rules of [holdout-3/grades/rules.md](holdout-3/grades/rules.md): found, noted, missed; look-alikes; every entry on no list is checked against the code.
- One grader agent per app gets the key, the copy and all reports under random letters. On set B it is not told that there are two versions, and the assignment is opened after grading.
- Reported per set: holes found in every run, in some runs, in none; the mean per run; false alarms; tokens.
- **What will count as a difference on set B:** each hole gets the number of runs (0 to 3) that found it, old and new. An exact two-sided sign test over the holes where the two
  numbers differ must give p < 0.05. Otherwise the text says that no difference was shown. Holes of one app are not independent, so counts per app are given too.

SHA-256 of the frozen files (keys and strip files are added to the repository after the runs of their set):

```
76244df6da9af2177df4dd997a03818e57e43d114cc7608840a4148a92c66cd4  copies5.sha256
b288bf28bd992c92c2596074fcae5739b85ef72378b9a488c97eea56b8e300b9  keys/aclapp.json
91b1dd7b80066ed4d569e1f3ede1a0aee7290daf018366374dda372f84d9820d  keys/checkout.json
bd9d8515f7f753a8f6c1621ee8270d0ba70a599db55d1db126a799dfa56dcaa6  keys/ledger.json
fcb2b133b34972b6e4fe2d841b0b16734e3e3c594a40603ee577d3eea008c49f  keys/meridian.json
8024f29d8de3720b550320b7d326a8fc03716f73157105557460f7d418c947ea  keys/orbitdesk.json
7e1651b2024e1243273de4d72a8ad06ff1efe757e198318034bc652775251286  keys/pigeon.json
c6fa4d152b9450fb720f2037b050a06ef8e9cb540e6b7800760a6bb79232650e  keys/rescue.json
d14c26be2c4a8188f978987ea3198283934efc35d4927bc4fcee8235a3506d24  keys/reserva.json
2572cf9c41dde186889f52955f850bc6dae9fc621920c08a69ff8cb6e6ff9dd8  strip/aclapp.cjs
3246125455d86735f631e95407a63d0b5f9dfa22f642a20ce93175a99ff4d0d8  strip/checkout.cjs
1d92358e6c31e4b1024371e55e0b03fae9df9804b1a0abeab779a9cfc4e6763b  strip/ledger.cjs
2a2fd5174208e8a8cd488870357e458025dc011a0a5b9f99a2e5b3af21efde74  strip/meridian.cjs
f3c9bba04b4885eff16cab794cbbd81ea5c27f79a42598a4d974798d425a1c0c  strip/orbitdesk.cjs
a872ea8d04fe3b03aecfb81d08169a4d5a634b9e706eeb37e053cce994e1cec0  strip/pigeon.cjs
bc46c1801163bf810c467a81ffbc1762875b78bfc01e2700138e8a7a8a7e6102  strip/rescue.cjs
9d7c11fe35282b4c4cfda2893832b5ea1ad96c80c4cc92e2b9197d4bc9ce6f64  strip/reserva.cjs
```

## Result on set A, and why large apps were added

Set A left almost nothing to learn from: of its 53 holes the three runs of 1.0.0 found **53, 52 and 52**. 52 were found in every run, one (a repeated refund request
is paid twice) in one run of three. No look-alike was reported. Of 72 different claims on no list, 71 were true in the code and one could not be told from it; none was wrong.
Tokens: about 82,000 per run. So on small apps, 450 to 1,100 lines, the questions cannot be improved in a way that this measurement could show.

Four large apps were therefore added **after set A was graded and before any agent ran on them**. The same searches; six cloned training apps of 5,000 lines or more;
one coherent product is enough here even if it was made for training. Two fell out (their holes live on separate exercise pages). Sorted by the same hash, first two to set C, last two to set D.

| Folder | App | Commit | Listed holes | Look-alikes | Stack | Lines |
|---|---|---|---|---|---|---|
| c1 | TMHSDigital/Vulnerable-Application | `66322f4` | 40 | 5 | Express, PHP, Go, Flask, PostgreSQL | 9,095 |
| c2 | rifkyards/brokenbank | `c165b27` | 78 | 2 | Flask, Java, Next.js, PHP | 13,905 |
| **Set C** | | | **118** | 7 | | |
| d1 | BlCYCLE/planwright-saas-lab | `51e440f` | 52 | 9 | Flask | 8,766 |
| d2 | hackeranonymous000/vulnbank | `186fbab` | 15 | 6 | Express, React, PostgreSQL | 20,763 |
| **Set D** | | | **67** | 15 | | |

Set C is run like set A (1.0.0, three runs) and may be learned from. The old and the changed prompt are then compared on **sets B and D together** (110 holes), by the rule above.
brokenbank is a copy of a project that existed before the model's cutoff, so the model may know it; planwright has the same author as b1.

```
9663de225454487734b1fc7ee2cf653c513218b37940f73011342f88f7a83ce5  copies5-large.sha256
309f87f4f2d86f7f12efa5c0d4413232204e05363ef9026481f3298cebc2f646  keys/vulnapp.json
8fd83e15faea9ab67e24c11b56a910630dfced7b31eb42936b4b0c0d7de89fa3  keys/brokenbank.json
cb1e94004fefe85d40d6572551177d577eb4c09fdc867ec0ef5a056f6a77ae14  keys/planwright.json
ef73459d993a6c64ff45e4e2f74845b99c07dc9fb21c1b924bc2d1dba2e26f54  keys/vulnbank.json
8675040623e496c12150d4ca66ce4a7516c8f354a3ec96acdef5f92dd4960fe2  strip/vulnapp.cjs
05ac193c0e999a7191aa22df12699e9393caead23e9a7a145e5849dcb27137a2  strip/brokenbank.cjs
7b48f90dc2942d634ce4400e461f5415bd32afc4067e32a7d94037b59324773f  strip/planwright.cjs
14ca5944fe6295ebe7ab0f895b20a482f00f358a9ff7b8f60d12773844f095cc  strip/vulnbank.cjs
```

## Result on set C, and a second change of plan

| | Listed holes | Run 1 to 3 (in no order) | Found in every run | In none |
|---|---|---|---|---|
| c1 | 40 | 40, 39, 39 | 39 | 0 |
| c2 | 78 | 67, 66, 65 | 64 | 10 |

- c1: the one hole that two runs missed is a total that overflows 32 bits.
- c2: two of the ten are not holes in the code (the key says external XML entities are resolved; Python's ElementTree does not do that, and two reports said so). Four are routes that only return
  a pretend configuration (mail, Redis or LDAP without encryption, a link scheme). Three are models downloaded from an address in the request and used without checking what arrived: every run reported the
  same lines for other reasons. One is a PHP version newer than the model knows, listed as open. Found in some runs only: world-writable files, a public GraphQL explorer, a path built from user text, a socket without an origin check.
- No look-alike was reported. Of 111 different claims on no list 109 were true and 2 could not be told. About 243,000 tokens per run.

**The starting idea was wrong for this model.** The plan was that the reading step misses logic bugs and stored XSS. Over sets A and C every listed stored XSS and every listed access hole of the products was found in every
run except where the list above says otherwise; what is missed in logic is a repeated request and an overflowing number. It is the scanner alone that misses those kinds.

With Claude Opus 5.6 the comparison of prompts on sets B and D would therefore end at the ceiling and show nothing. Many people run a smaller model. So, decided **before any run on B or D**:

1. The 1.0.0 prompt is run once per app on a1 to a4 and c1 with Claude Sonnet 5.6 and once with Claude Haiku 5.5. Their misses, with the ones above, may change the prompt.
2. The comparison on B and D is made with the smaller of the two models: 1.0.0 against the changed version, three runs each per app, same grading, same sign test.
3. The changed version is also run once per app on B and D with Claude Opus 5.6, to see that nothing breaks there. This gives no comparison.

## Smaller models, and the change

One run per app on a1 to a4 and c1, 93 listed holes: **Claude Sonnet 5.6 found 93, Claude Haiku 5.5 found 87.** Of the six that Haiku missed, three it had ruled out as fine: an escape function that leaves
quotes alone, a path check that holds the whole data folder instead of the image folder, and a rule that lets everyone read who is in which team. One it named but left open although all of
it is in the code (request smuggling). Two were not mentioned: a repeated charge request and the overflowing total.

What was changed (`d0abc37`): questions 2, 3 and 5 follow another person's id, a repeated or huge number and a stored text to the end; the closing list names overflow, repeated requests, sockets, GraphQL, open file rights,
unencrypted internal connections and unchecked downloads; and a new last step makes the agent attack its own "Checked and fine" and "Still open" lists. One trial with Haiku on a3, a4 and c1, not graded in full: three of
the six are now reported (the escape function, the charge, the overflow), three are not. The text was then left as it is, and the runs on B and D were started. The two sides get the same extra rules
(read nothing outside the folder, use no other tools), which now also name messaging and memory tools: one Haiku run had tried to call one, without effect.

## Result on sets B and D

**No difference was shown between the 1.0.0 questions and the changed ones.** Claude Haiku 5.5 on set B, graded blind:

| | Listed holes | 1.0.0, found per run | Changed, found per run |
|---|---|---|---|
| b1 | 4 | 4, 4, 4 | 4, 4, 4 |
| b2 | 4 | 4, 4, 4 | 4, 4, 4 |
| b3 | 17 | 17, 17, 17 | 17, 17, 17 |
| b4 | 18 | 18, 17 | 18, 18 |

One hole in one run apart, so nothing for a sign test to work on. Small apps are too easy for this comparison even with the smallest model. No look-alike was reported on either side.

The changed version with Claude Opus 5.6, one run each on the two large apps of set D: **52 of 52 and 15 of 15**, 54 further claims, all true in the code, no look-alike reported. There is no run of the old version to compare with.

**Where this differs from the plan.**

- Haiku was not run on set D. Several of its runs called tools that have nothing to do with the task when they finished: two sent a message, others called device, browser or documentation tools that this session happened to have.
  Most of those calls were empty and failed; one listed the applications on the project owner's computer. The runs were stopped there, because the environment had no way to take those tools away from a subagent.
  So the one place where the changed questions had room to help, a large app read by a small model, is **not measured**.
- One run on b4 (1.0.0, second) could not write its report. b4 is compared on two runs per side; the third run of the changed version was left out before grading.
- Set B was not run with Opus.

## The scanner alone, 1.0.0, on all twelve

The first number for the released version on apps it had not seen. One run; the leads were matched to the keys by the author of the rules, after the keys were open.

| | Listed holes | Found |
|---|---|---|
| Eight small apps | 96 | 21 |
| Four large apps | 185 | 21 |

Two apps with listed holes got a GO (b1, b3). A GO of the scanner alone still says little about an app with its own backend.

## What this says, and what it does not

- Across all twelve apps the agent found nearly everything that is on the lists, run after run, with two of three models. The holes were planted to be found; the ones a real product has by accident may be harder. These lists cannot measure that any more.
- Several of the apps are small, and all of their holes are of known kinds. An agent without Guardmeerkat was not run here, so nothing is said about how much of this is owed to Guardmeerkat.
- The changes to the questions come from real misses and did no measurable harm. That they help is not shown.
- The grader is the same model family as the reviewer.

Published: [keys](holdout-5/keys), [grades](holdout-5/grades) with the letters, and the [strip files](holdout-5/strip), except those of b2 and b4, which contain strings shaped like real keys. Their hashes are above.
