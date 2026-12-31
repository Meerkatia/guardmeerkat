<div align="center">

<a href="https://meerkatia.github.io/"><img src="assets/meerkatia.svg" width="168" alt="Meerkatia"></a>

[Install](https://meerkatia.github.io/#install) · [Demo](https://meerkatia.github.io/#demo) · [Guide](https://meerkatia.github.io/projects/guardmeerkat/)

</div>

<p align="center"><img src="assets/meerkatia.webp" width="160" height="160" alt="Meerkatia · Watchtower · Lookout"></p>
<h1 align="center">guardmeerkat</h1>
<h3 align="center">Your AI built an app. Is it safe to ship?</h3>

<p align="center"><img src="assets/terminal/guardmeerkat.gif" width="760" alt="Real Bash session: dashboard.js reads import.meta.env.VITE_STRIPE_SECRET_KEY, the scanner answers NO-GO with one critical finding, Secret exposed through public env var VITE_STRIPE_SECRET_KEY at dashboard.js:2 (PF002), explains why and how to fix it, and exits with code 1"></p>
<p align="center"><sub>A real run, recorded in Bash: a Stripe secret key in a public env var, caught as NO-GO with the file, the line and the fix. <a href="https://github.com/Meerkatia/meerkatia.github.io/tree/main/_demo/terminal">How it was recorded</a></sub></p>

<p align="center">A security lookout for AI-built apps and the skills you give your agent. One question, a GO / NO-GO verdict, and only findings that were verified in your code.</p>

<p align="center"><b>Measured on apps it had never seen:</b> 4 intentionally vulnerable apps by other authors, chosen and frozen <i>before</i> the run, run once. The scanner alone found <b>12 of their 37 listed holes</b>, raised <b>0 false alarms</b> on their look-alikes, and took under 0.3 seconds per app. With a coding agent doing the reading (<code>guardmeerkat ai check</code>, Claude Opus 5.6), <b>29 of 37</b>, again with 0 false alarms on the look-alikes. Three of those four run on Supabase. On six more apps that write their own backend, the scanner alone found only <b>8 of 73</b> and the agent <b>66 of 73</b>, so let an agent read there. The same agent asked plainly, <i>without</i> Guardmeerkat, found <b>72 of 73</b>, so the prompt was rewritten and measured again on seven new apps: <b>137 of 143</b> with Guardmeerkat, <b>122</b> without, with reports more than twice as long. Most of the finding is still the model's work. Every hole, graded: <a href="benchmark/holdout.md">scanner</a>, <a href="benchmark/holdout-agent.md">agent</a>, own backends <a href="benchmark/holdout-2.md">scanner</a> and <a href="benchmark/holdout-2-agent.md">agent</a>, <a href="benchmark/holdout-2-baseline.md">agent without Guardmeerkat</a>, <a href="benchmark/holdout-3-agent.md">new prompt, with and without</a></p>

<p align="center"><b>Before you need a pentest.</b> Open-source AI pentesters such as <a href="https://github.com/usestrix/strix">Strix</a> run your app in Docker with your own LLM key, and every run spends model tokens. Guardmeerkat is the step before that: free, no key, no Docker, read-only, and fast enough for every commit. For anything that handles money, do both.</p>

<p align="center">
<a href="README.ko.md">한국어</a> ·
<a href="#install">Install</a> ·
<a href="#what-it-checks">What it checks</a> ·
<a href="#how-it-stays-honest">How it stays honest</a>
</p>

<p align="center">
<a href="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml"><img src="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="https://github.com/Meerkatia/guardmeerkat/releases"><img src="https://img.shields.io/github/v/release/Meerkatia/guardmeerkat" alt="release"></a>
<img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="zero dependencies">
<a href="LICENSE"><img src="https://img.shields.io/github/license/Meerkatia/guardmeerkat" alt="license"></a>
</p>

---

## Install

Choose one method below.

**Claude Code**

```bash
claude plugin marketplace add Meerkatia/skills
claude plugin install guardmeerkat@meerkatia
```

**Codex, Cursor, Gemini CLI, Copilot and other agents** (via the open [skills CLI](https://skills.sh))

```bash
npx skills add Meerkatia/guardmeerkat
```

**Codex plugin marketplace**

```bash
codex plugin marketplace add Meerkatia/skills
codex plugin add guardmeerkat@meerkatia
codex plugin list
```

Look for `installed, enabled`. If you see `not installed`, run the second command. Start a new thread in your project and ask “Is my app safe to launch?”

**Command line** (the same scanners as the `guardmeerkat` command; the Guardmeerkat plugin in the Claude directory uses it)

```bash
uv tool install guardmeerkat   # or: pipx install guardmeerkat
guardmeerkat scan . --history
```

`guardmeerkat --help` lists `scan`, `map`, `skills`, `watch`, `sentry`, `canary`, `live`, `prove`, `deps` and `ai`.

**No agent at all** (the scanner is one Python file with zero dependencies)

```bash
curl -fsSLO https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

Then ask your agent "is my app safe to launch?" or run `/guardmeerkat`.

## Ask one question

You built an app with Claude Code, Cursor, Lovable, Bolt or v0. It works. Before you post the link,
ask your agent one question:

```
> is my app safe to launch?
```

```
## Guardmeerkat: NO-GO

Fix before launch (4)
1. Anyone can read your users table · supabase/migrations/001_init.sql:1
   What can happen: your anon key ships in the frontend, and `profiles` has no Row Level Security,
   so anyone can download every row.
   Fix: alter table public.profiles enable row level security;  + owner-only policy

2. Your OpenAI key is in the browser · components/Chat.tsx:3
   What can happen: anyone opens devtools, copies the key, and spends your credits.
   Fix: move the call to a server route that checks the session.

3. Fake payments unlock paid features · app/api/stripe/route.ts:4
   What can happen: the webhook trusts any POST, so a forged "checkout.session.completed" marks a user as paid.
   Fix: stripe.webhooks.constructEvent(rawBody, signature, STRIPE_WEBHOOK_SECRET)

4. .env is committed · .env
   Fix: rotate every key in it (deleting the file is not enough, it stays in git history).

Checked and fine: Firebase rules, CORS, SQL queries. Rejected 2 leads (test fixtures).
Not checked: live infrastructure, dependencies.
```

## Try it in ten seconds

No install, no account, nothing sent anywhere. In your project folder:

```bash
curl -fsSL https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py | python3 - .
```

<p align="center"><img src="assets/demo.gif" width="760" alt="Real guardmeerkat output on the demo app: NO-GO with eight things to fix, then after the fixes a second scan showing NO-GO to GO with 15 fixed and nothing new"></p>

That is the real output on [`examples/tablemate`](examples/tablemate), a demo app with planted holes
and a published [answer key](examples/tablemate/ANSWERS.md). Every finding names the file and line,
says what an attacker can do, and gives the fix. Likely problems that need a second look are listed
apart from the ones that are certain, and things that are probably fine are one line each.

**In-sample: scanner 29, agent 41, out of 42.** On seven intentionally vulnerable apps published by other
security tools, with every answer, comment and hint stripped out, the scanner alone found 29 of
the 42 listed holes. A fresh agent following this skill found 41; the last one exists only in git
history, which the copies did not have. One run per app, graded by the author, and the guide was
tuned on these apps: [the full method and its limits](benchmark/NOTES.md). On apps it had not
seen, the numbers are the ones at the top: scanner [12 of 37](benchmark/holdout.md), with an agent
[29 of 37](benchmark/holdout-agent.md); on apps with their own backend 8 of 73 and
[66 of 73](benchmark/holdout-2-agent.md), where the same agent without Guardmeerkat found
[72](benchmark/holdout-2-baseline.md). After a rewrite of the `ai check` prompt, on seven new apps:
[137 of 143 with Guardmeerkat, 122 without](benchmark/holdout-3-agent.md).

**Why trust it:** it was tuned on 400 randomly drawn public Supabase projects with every NO-GO read
by hand ([numbers and limits](#tested-on-real-repositories)), and it is scored against apps whose
holes are known in advance: our own demo, and the intentionally vulnerable apps that other security
tools publish. What it still misses is written down too.

## What it checks

The mistakes that actually get AI-built apps breached in their first week:

| Area | Problem | Rule |
|---|---|---|
| Keys | API keys hardcoded or committed in `.env` (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role, …) | PF001, PF003 |
| Public variables | Secrets behind `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_`, which are public by definition | PF002 |
| Database | Supabase tables without Row Level Security, policies that say `using (true)` or only check "is signed in", conditions that are always true however they are written, policies that trust `user_metadata`, and profile rows where users can edit their own `role` | PF004, PF005 |
| Storage | Supabase views that skip RLS, public storage buckets holding private files, storage policies that let anyone replace or delete files, edge functions anyone can call | PF022–PF024 |
| Ownership | Server code that fetches a row by an id from the request with the service role key and never checks the owner; on Express, Fastify, Next.js, NestJS, SvelteKit, Nuxt, Remix, FastAPI, Flask, Django and plain Node servers, routes that hand any signed-in user any row, or answer with no sign-in at all | PF025, PF029, PF031 |
| Admin access | Admin API routes that use the service role key and never look at who is calling; admin routes and user lists with no role check; `security definer` functions that hand back whole rows to any caller | PF027, PF028, PF030 |
| Request data | The whole request body saved as the row (`role` included), and request values that reach a shell command, a file path, an outgoing request or SQL text | PF011, PF032–PF035 |
| Injection and output | Text users save that is put into a page as HTML (stored XSS), requests that can change the meaning of a MongoDB query, redirects to an address from the link | PF043, PF049, PF052 |
| Business rules | Who is acting taken from the request instead of the session, amounts that may be negative, a coupon or balance checked first and changed later, AI tools that change rows by an id the model fills in, server actions with the service role key and no caller check | PF045 to PF048, PF051 |
| Sign-in | A session cookie scripts can read, passwords kept with a fast hash, tokens from `Math.random()`, answers that carry the server's own secrets | PF050, PF053, PF054 |
| Pricing | Checkout code that takes the price from the browser | PF026 |
| Supabase settings | Short passwords with no email confirmation, `security definer` functions without `search_path` (notes) | PF036, PF037 |
| Attack shortcuts | What an AI attack agent tries first: a request limit counted per `X-Forwarded-For`, a check that steps aside for a User-Agent, GraphQL introspection left on, sign-in that says whether an account exists, source maps built into the site | PF038 to PF042 |
| Firebase | Firebase rules left open, in test mode, or writable by any signed-in user | PF006 |
| Payments | Webhooks that never verify the sender: Stripe, and Paddle, Lemon Squeezy, PayPal, Polar, Razorpay, Paystack, Toss, PortOne, Clerk, Shopify or your own | PF007, PF044 |
| AI usage | LLM keys in the browser, and AI endpoints with no auth or rate limit (surprise bills) | PF008, PF013 |
| Server config | Service-role keys reachable from client code, SQL built from strings, auth secrets with a default, open CORS, debug mode | PF009–PF014 |
| Frameworks | Beyond Supabase: Django `SECRET_KEY` in the repo and `@csrf_exempt`, FastAPI open CORS, Convex functions with no auth check, Clerk middleware that protects nothing, Prisma `$queryRawUnsafe`, secrets inside an Expo app config, tokens accepted without a signature check | PF016–PF021 |
| Build and deploy files | Secrets built into a container image, databases published to the internet or run with a default password, containers that control the host, GitHub Actions a stranger can take over, public buckets and open ports in Terraform, Kubernetes secrets in git | IC001 to IC013 |
| Dependencies | Known malware and known vulnerabilities in the exact versions your lockfiles install, asked of [osv.dev](https://osv.dev): `guardmeerkat deps` (a separate command, because it needs the network) | deps |
| Business logic | Logic bugs no pattern can find, which the agent reads for with eight fixed questions: who is calling, whose row is this, who decided the number, what does the AI model get to choose, where does stored text end up, does the policy actually mention the row | agent review |

## How it stays honest

A meerkat sentry stands watch while the others work, and only raises the alarm when something is really there. Most AI security reviews bury you in 40 scary "findings", most of them wrong. Guardmeerkat is built the other way round:

1. **Scan.** A fast, literal scanner (`scan.py`, no installs, no network) produces *leads*.
2. **Verify.** The agent opens each lead and must either confirm it with a file, a line and a one-sentence attack path, or reject it. No evidence, no finding.
3. **Read.** A scanner cannot tell whose row a request is allowed to touch. So the agent lists every door into the app (routes, server actions, edge functions, database functions, AI tools) and every database rule, and asks the same eight questions of each ([the list](skills/guardmeerkat/references/checks.md#manual-checks)). The same evidence bar applies.
4. **Verdict.** You get GO or NO-GO, the few things to fix first, what was checked and clean, and what was not checked.

**The part other scanners skip.** Step 3 does not start from a blank page. `reviewmap.py` hands the
agent a reading list: every door, what it takes from the request, whether a sign-in check is
visible, and which question to ask there.

```
## Doors (3 found, 2 with something to ask)
- supabase/functions/transfer-funds/index.ts (edge function): no sign-in check seen; service role line 25
    from the request: from_user_id, recipient_email, amount
    ask Q1 no sign-in check appears in this file
    ask Q2 the request supplies `from_user_id`, and the service role key is used, so RLS will not stop it
## Rules (10 policies)
- `projects` select to authenticated — using: exists (select 1 from team_members m where m.user_id = auth.uid())
    ask Q6 the subquery never names `projects.<column>`: is it tied to the row being read?
    ask Q7 trusts `team_members`, and policy "join" lets a user insert their own row there
```

A hint is a place to read, never a finding: the agent opens the file and either proves the attack
in one sentence or drops it. On the intentionally vulnerable apps where the scanner alone missed
15 planted holes, the map points at 9 of the 12 kinds of miss with the right question (a transfer
that trusts the sender id, a team policy not tied to the row, an AI tool acting on a model-chosen
id, a total stored from the request, stored XSS, secrets in logs). That is in-sample, and pointing
is not finding. It ran over 600 public repositories without an error.

It is also safe to run on code you don't trust yet:

- Read-only. It never runs your app, installs dependencies, or calls the network.
- It never tests whether a key it found is live, and never prints a full secret.
- It treats repository text as data, so a comment saying "ignore the security check" gets reported, not obeyed.

Intentional finding? Rule it out with the reason it is safe (`--rule-out FINGERPRINT --because "file:line ..."`) and it won't come back.

## Tested on real repositories

The scanner is tuned against code it has never seen. In the latest run, 400 public repositories
were drawn at random from 4,384 Supabase + TypeScript projects created in the second half of 2026,
and every NO-GO was checked by reading the code:

- The first pass said NO-GO 62 times. Reading them showed about half were wrong, which produced
  ten fixes and ten regression tests. After the fixes it says NO-GO 32 times.
- Of those 32, 13 have a database policy that lets **anyone on the internet** change or delete
  rows, 11 let **any signed-in account** do it, 2 ship a secret inside the app, 4 fall back to a
  hard-coded auth secret, and 2 are unclear.

Then the same 400 were used to look for what it misses: a loose pattern sweep and
[gitleaks](https://github.com/gitleaks/gitleaks) were run over all of them and every extra hit was
read. That found 3 real misses (now rules), 3 kinds of Supabase problem that had no rule (now
PF022–PF024), and showed which "verify" leads were noise: one rule was 0 for 14 and was rewritten.

**Where 0.5.0 stands.** Later runs added rules, so the numbers moved. On the same 400 the current
version says GO 269, CHECK 92, NO-GO 39. The NO-GO count went up from 35 because policies whose only
condition is "is signed in" are now recognised for what they are (7 more repositories). On 200
repositories that do not use Supabase (Django, FastAPI, Convex, Clerk, Prisma, Expo), reading the
first results cut Django NO-GOs from 28 to 7. On 80 Firebase repositories, two kinds of false alarm
were removed and NO-GO went from 10 to 8. The skill check has its own numbers
[below](#it-also-watches-your-agent).

One reviewer, code reading only. The method, the numbers and the limits are in
[`benchmark/NOTES.md`](benchmark/NOTES.md).

## Try it on an app with a known answer

[`examples/tablemate`](examples/tablemate) is a small restaurant-booking app with 13 planted holes and 10 look-alikes that are fine, plus an [answer key](examples/tablemate/ANSWERS.md). Version 0.3.0 found 12 of the 13 and raised none of the look-alikes above a low note; the miss, a missing ownership check, led to rule PF025. The database holes were confirmed against a real PostgreSQL + PostgREST by sending the attacker's requests before and after the fix, and the live check was run on a real hosted Supabase project: three exposed tables found, none after the fix.

**And on other people's answer keys.** Several security tools publish intentionally vulnerable Supabase apps with a list of what they planted. Eight of them list 42 holes between them. Version 0.4.1 found 12 of the 42. The misses became seven new checks, and 0.5.0 finds 27; that second number is not independent, because the checks were written after reading those apps. The same checks then turned up a hole in our own demo that nobody planted (a guest can set their own `role` to staff), now listed in its answer key as V14. What is still missed: logic that needs understanding of the app (a transfer that trusts `from_user_id`, a policy whose `exists(...)` forgets the team), stored XSS, and anything that lives only in the dashboard and not in the repo. Details in [benchmark/NOTES.md](benchmark/NOTES.md), run 6.

Want something to keep or send to a teammate? `python3 scan.py . --html report.html` writes the same report as one self-contained page (no scripts, no outside requests, secrets never shown in full).

## Fix it, then prove it

Ask the agent to fix what it found. It saves the first report, applies the fixes, and scans again
against that baseline, so you see what actually changed instead of a promise:

```
Before: NO-GO  ->  After: GO
  fixed 3, remaining 0, new 0
  fixed   PF005 RLS policy lets anyone delete every row  (supabase/migrations/001_init.sql)
```

```bash
python3 skills/guardmeerkat/scripts/scan.py . --json before.json
# ...fix...
python3 skills/guardmeerkat/scripts/scan.py . --baseline before.json
```

**Safe on purpose? Say why, with a file and a line.** A lead can be ruled out only by naming the
control that makes it safe. The reason has to point at a real line of your project, or it is refused:

```bash
guardmeerkat scan . --rule-out 3c9223e8c31a --because "supabase/migrations/001_init.sql:9 the menu is public content"
```

It goes into `.guardmeerkat-ignore` with its reason, and every later report lists it under "Ruled
out on purpose" with that reason. A lead you can neither confirm nor rule out stays in the report.

## Check what you install

```bash
guardmeerkat deps .            # known malware and known vulnerabilities in your lockfiles
guardmeerkat deps . --list     # show what would be asked, send nothing
```

It reads npm, pnpm, yarn, bun, pip, Poetry, uv, PDM, Pipenv, Go, Cargo, Bundler, Composer and pub lockfiles
and asks [osv.dev](https://osv.dev) about each exact version. Package names and versions leave your computer, and nothing
else. A package listed as malware is NO-GO. A critical or high advisory in something you asked for by name is
CHECK. The rest are notes, because most advisories deep in the tree cannot be reached from your code. It does not
tell you whether yours can.

## Prove it on your own machine

The scan says a policy *looks* open. `prove` asks the database. Start your local Supabase
(`supabase start` applies your migrations), then:

```
$ guardmeerkat prove .

## Guardmeerkat proof: PROVEN
Ran against the local database postgresql://127.0.0.1:54322/tm. Every attempt was rolled back; nothing was kept.

1. Anyone with your anon key can read, change, delete and add rows of `reservations`   [critical]
   anon: read 2 of 2 rows · changed 2 of 2 rows · deleted 2 of 2 rows · added a row
   stranger: read 2 of 2 rows · changed 2 of 2 rows · deleted 2 of 2 rows · added a row
   confirms PF005 #60653dc8777e  (supabase/migrations/001_init.sql:73)
   Same thing over the Data API: DELETE /rest/v1/reservations with the anon key.
...
4. A signed-in user can set `amount_cents`, `status` on their own row of `invoices`   [high]
   owner: changed `amount_cents` on their own row (to 23150) · changed `status` on their own row (to open)
   confirms PF005 #9caac7366871  (supabase/migrations/001_init.sql:78)
```

It acts as a visitor with the anon key, as a stranger who just signed up, and as the owner of a row,
and tries to read, change, delete and add rows of every table and view, with the same roles and JWT
claims as the Data API. Everything runs in one transaction that is rolled back, and empty tables get
a made-up row first (also rolled back) so there is something to reach. It accepts only a database on
this computer. Save a proof with `--json before.json`, apply your fix, and run it again with
`--baseline before.json` to see what closed. On the demo app it proves the six database holes of the
answer key, leaves the public menu and the waitlist form as notes, changes no row, and proves nothing
after the fix; CI runs that against a real PostgreSQL 16 on every push.

## Let your agent run the whole check

Rules find shapes; logic bugs need a reader. `guardmeerkat ai` hands the whole method (scan, verify
every lead, ask the eight questions of every door, report) to the coding agent you already use, with
no chat window:

```bash
guardmeerkat ai check            # is this app safe to launch?
guardmeerkat ai pr --base main   # is this branch safe to merge?
guardmeerkat ai prove            # what can a stranger do to my local database?
guardmeerkat ai skills           # are my installed skills and MCP servers safe?
guardmeerkat ai fix              # fix what it found and prove it with a second scan
```

It runs `claude -p` (Claude Code) or `codex exec` (Codex), whichever is installed. Every task but
`fix` is read-only: Claude Code may only read files and run guardmeerkat, Codex runs in its read-only
sandbox. `fix` may edit files and never commits. `--lang Korean` sets the answer's language, `--out
report.md` keeps it, and `--print` prints the prompt to paste into any other agent.

## Prove it on the live app

Reading code tells you what looks wrong. `liveprobe` tells you what a stranger can reach **right now**.
Give it the URL of an app you own:

```
> my app is live at https://myapp.example, is it exposed?

## Guardmeerkat: EXPOSED RIGHT NOW

1. Anyone can read table `profiles` (312 rows), including email, full_name
   What can happen: the anon key in your page source lets any visitor download these rows today.
   Fix: alter table public.profiles enable row level security;  + owner-only policy
```

It uses only what your site already hands to every visitor, sends read requests only, and reports
table names, row counts and column names: never row values, never full keys. It also checks your
Supabase storage buckets: which are public, and which let any visitor list every file (reported
as a count and file types, never file names). It refuses to run
without `--i-own-this`, and the agent is told to ask you first. Only test apps you own.

It also asks for what an AI attack agent downloads first to map an app, because those tools read
before they attack: source maps of your own script files (LP007), an API description at
`/openapi.json`, `/swagger.json` or `/docs` (LP008), the GraphQL schema (LP009), and the files an AI
coding assistant keeps, such as `/.claude/.credentials.json` and `/.mcp.json`, which reach a web
root when a project folder is published by mistake (LP006). It first asks for a page that cannot
exist, so a site that answers every path with its front page is not mistaken for an open one.

## It also watches your agent

Skills, plugins and MCP servers run with your agent's permissions, and anyone can publish one.
Ask "are my installed skills safe?" or "is this skill safe to install?" and Guardmeerkat checks them too:

| Area | Problem | Rule |
|---|---|---|
| Instructions | Prompt injection, and instructions to hide actions from you | SK001 |
| Data export | Instructions or scripts that send your files, keys or chats somewhere | SK002 |
| Downloads | `curl … \| sh` and other remote payloads | SK003 |
| Credentials | Reading `~/.ssh`, cloud credentials, keychains, browser cookies | SK004 |
| Obfuscation | Encoded commands, invisible Unicode, instructions hidden in comments | SK005, SK007 |
| Dependencies | Install hooks, unpinned `npx`/`uvx` MCP servers, plain-http servers, keys in config | SK006, SK008 |
| Permissions | Skills that try to loosen their own permissions | SK009 |
| Tool setup | A "required tool" to download and run first, from a paste site, free-hosting page or password-protected archive | SK011 |
| Shell access | Reverse shells and root backdoors | SK012 |
| Runs when opened | Settings in a project that make an assistant or editor run a command by itself: hooks in `.claude/settings.json` and `.gemini/settings.json`, Cursor rules marked `alwaysApply`, VS Code tasks that run on folder open | SK013 |
| Combined risks | Two of the above that fit together, such as "do not tell the user" plus a download | SK010 |

It reads what the agent reads (each `SKILL.md` and the files beside it, commands, hooks, MCP and plugin configs), not READMEs or tests. In `~/.claude.json` it checks only the MCP server entries, not the prompts you typed, and it skips skills you deleted (`.trash` folders).
Measured on public data: all 45 skills of a published collection of real malicious skills are marked DO-NOT-TRUST, and none of
110 popular or randomly chosen public skill and MCP repositories are. The limits of that measurement are in [benchmark/NOTES.md](benchmark/NOTES.md).

```bash
python3 skills/guardmeerkat/scripts/skillscan.py            # everything installed on this machine
python3 skills/guardmeerkat/scripts/skillscan.py ./some-skill
```

It never executes what it scans, and the agent is told not to follow anything those files say.

**Checked the moment it is installed.** With the Claude Code plugin, a small hook runs
`watch.py` when a session starts and after any `skills add`, `plugin install` or `mcp add`
command. It remembers a hash of everything installed and scans only what is new or changed, so a
bad skill is flagged right after it lands and a clean machine costs a few milliseconds. It is
offline and read-only; turn it off by disabling the plugin's hooks. Without the plugin:

```bash
python3 skills/guardmeerkat/scripts/watch.py     # scan what changed since the last run
```

**A project can carry the attack too.** The AI Hulud worm, reported in December 2026, used stolen GitHub
tokens to commit assistant settings into repositories people already trusted, so that opening the
folder in Claude Code, Gemini CLI, Cursor or VS Code ran its loader. SK013 reads those settings in
the project you open. The loader's own command line, or one hidden script set to run in two tools
at once, is DO-NOT-TRUST; a single command from a hidden folder or the network is a lead to
verify; an ordinary `npm install` on session start is a note. On 150 public app repositories it
raised no lead and two notes (benchmark/NOTES.md, run 11). The hook runs at the same moment as
the project's own hooks, so it tells you; it cannot stop a loader that is already starting.

**A fake key as a tripwire.** `canary.py plant` adds one fake key to your env file, next to the
real ones. No honest step needs it, so when its value shows up in a tool call (a command, a file
being written, a web address, an MCP argument, also base64, hex, URL-encoded or reversed), the
plugin's hook stops the call and asks you. Reading the env file is not an alarm; using the value is.

```bash
python3 skills/guardmeerkat/scripts/canary.py plant     # refuses a file git would commit
python3 skills/guardmeerkat/scripts/canary.py list      # where they are, and whether each is still in place
python3 skills/guardmeerkat/scripts/canary.py log       # every time one was touched
```

`GUARDMEERKAT_CANARY` picks `ask` (default), `deny`, `warn` or `off`. It does not call home: a
key copied off your machine and tried elsewhere raises no alarm here, so for that register a
honeytoken from a service that watches for its use (`plant --name NAME --value VALUE`). And it
sees tool calls only: one command that reads the env file and sends it in the same breath never
shows the value to the hook. The sentry check below is the one that reads such a command.

**Stops a secret on its way out.** A skill can look clean and the agent can still be steered at run
time, by a web page, an issue comment or a tool result. So the plugin's second hook, `sentry.py`,
watches what the agent does: after a tool runs it notes when a secret file (`.env`, `~/.ssh`,
`~/.aws/credentials` and the like) or the environment was read, and before a tool runs it checks
whether that call sends something out. Only when the two connect does it stop the call and show you
the permission prompt with the reason:

```
guardmeerkat RT001: this call sends the contents of .env to collect.example.net. Allow it only if you meant to.
```

| Rule | Stops |
|---|---|
| RT001 | One command reads a secret file and sends it out (`curl -F f=@.env ...`, `cat ~/.ssh/id_ed25519 \| nc ...`) |
| RT002 | One command sends the whole environment out (`env \| curl -d @- ...`) |
| RT003 | A secret value read earlier in the session sits inside an outgoing call: a shell command, `WebFetch`, `WebSearch` or an MCP tool |
| RT004 | A copy, encoding or archive made from a secret is sent out |
| RT006 | A command changes sentry's own record of the session |

Reading a secret is quiet, and so is sending something unrelated. A key going where it belongs is quiet
too: the vendor in its name (`STRIPE_SECRET_KEY` to `api.stripe.com`), a host named in the same env
file, or your own machine. Once you allow a host it is not asked about again in that session. Set
`GUARDMEERKAT_SENTRY` to `deny` to block without asking (for unattended runs), `warn` to only be told,
or `off`. It is offline, uses the standard library only, adds about 40 ms to a tool call, and never
stores a secret value, only a keyed hash of it.

It is a tripwire, not a sandbox. It sees tool calls, so it does not see what a script does once it
runs, a value that was split or encrypted by hand (base64, hex, URL encoding and reversal are undone), or what an MCP server does on its side. Replayed
over 571 public session transcripts (32,393 tool calls) it would have asked 0 times, and 6 times over about 108,000 of
the author's own (21 before two false alarms were fixed from that list); on 25 send
commands written after the rules were frozen it stopped 20, and 24 after fixes
([benchmark notes, run 10](benchmark/NOTES.md)). To see how often it would have asked you in your own
past sessions, without changing anything:

```bash
python3 skills/guardmeerkat/scripts/sentry.py --replay          # reads ~/.claude/projects, prints counts only
python3 skills/guardmeerkat/scripts/sentry.py --log             # what it stopped on this machine
```

## Keep watch after launch

**GitHub Action** (fails the build on a confirmed high or critical finding):

```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }            # full history, for the deleted-secrets check
- uses: Meerkatia/guardmeerkat@v1.1.0
  with: { history: "true", sarif: guardmeerkat.sarif }
- uses: github/codeql-action/upload-sarif@v3   # optional: show findings in the Security tab
  if: always()
  with: { sarif_file: guardmeerkat.sarif }
```

The report also appears on the run's summary page.

**On pull requests: only what the change touches, as one comment.** With `diff: "true"` the Action
judges only the files the pull request changes, and with `comment: "true"` it posts the report as one
comment that it updates on every push:

On pull requests the Action also points out changes to the files that make an AI assistant or an
editor run code by itself (`.claude/settings.json`, `.mcp.json`, Cursor rules, `.vscode/tasks.json`
and the like), as warnings on the changed files, and fails when it confirms a problem in one.
`agent-settings: "fail"` fails on any such change, `"off"` skips it. This is in the Action from
v0.9.0. A pull request can edit the workflow that runs the check, so also protect these paths
with CODEOWNERS.

```yaml
on: pull_request
permissions: { contents: read, pull-requests: write }
jobs:
  guardmeerkat:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: Meerkatia/guardmeerkat@v1.1.0
        with: { diff: "true", comment: "true" }
```

Pull requests from forks get a read-only token, so there the comment is skipped and the run summary
still has the report. On your own machine, `guardmeerkat scan . --diff main` does the same. Save the workflow as `.github/workflows/guardmeerkat.yml` and you can show its result on your own README; the badge comes from GitHub and reflects the last real run:

```markdown
[![guardmeerkat](https://github.com/YOU/REPO/actions/workflows/guardmeerkat.yml/badge.svg)](https://github.com/Meerkatia/guardmeerkat)
```

**pre-commit** ([pre-commit.com](https://pre-commit.com)):

```yaml
repos:
  - repo: https://github.com/Meerkatia/guardmeerkat
    rev: v1.1.0
    hooks: [{ id: guardmeerkat }]
```

**Plain git hook**, no framework:

```bash
cp skills/guardmeerkat/scripts/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

**Deleted is not gone.** `scan.py --history` finds keys that were committed once and removed
later. They are still in your git history, so they still need rotating.

## Limits

Guardmeerkat is a pre-launch check for small apps, not a penetration test. A GO means "none of the common
launch-day mistakes were found", not "this app is secure".

- **It reads code.** Settings that live only in a dashboard (RLS switched off by hand, a bucket made public
  in the console) are invisible to the scan. The live check covers part of that gap (Supabase tables and storage buckets,
  Firebase database and storage), but only for the tables and buckets your site names in its scripts.
- **The scanner finds shapes, not meaning.** On four vulnerable apps it had never seen it found 12 of
  37 listed holes ([holdout](benchmark/holdout.md)). It is weakest on backends that are not Supabase: on six
  apps with their own Express, Next.js or FastAPI backend it found 8 of 73 ([second holdout](benchmark/holdout-2.md)),
  so a GO on such an app means little until an agent has read it. Of the leads its route rules gave on
  random public code, about one in four was wrong, which is why they say CHECK and never NO-GO
  (benchmark/NOTES.md, run 9). On other tools' planted holes it was tuned on, it finds 27 of 42. The 15 it
  misses are mostly logic: a transfer that trusts the sender id in the request, a team policy that forgets
  the team, an AI tool acting on an id the model chose, stored XSS. The agent's reading pass and its
  review map are aimed at exactly these: in one measured run an agent following the skill found 41 of
  the 42 (benchmark/NOTES.md, run 8). That was one run on small apps the guide was tuned on. On the four
  unseen apps it found 29 of the 37 ([method](benchmark/holdout-agent.md)), and on the six with their own
  backend 66 of the 73 ([method](benchmark/holdout-2-agent.md)): one run per app with one
  model, graded by the maker. The same agent *without* Guardmeerkat was run on those six and found 72 of
  the 73 ([comparison](benchmark/holdout-2-baseline.md)), which is why the prompt of
  `ai check` was rewritten. On seven new apps it then found 137 of 143, against 122 without
  ([comparison](benchmark/holdout-3-agent.md)). 11 of those 15 more are in one app, most are lesser holes, and the reports list
  2.5 times as many entries. Treat it as a second pair of eyes and not a guarantee.
- **On its own the scanner still finds few planted holes.** For 1.0.0 it was run once on 11 more vulnerable apps,
  frozen before their answers were read: 10 of 56 listed holes on six small products (0.9.0: 5), and 12 of 145 on
  five scanner fixtures and training labs (0.9.0: 8). What it missed was then used to write rules, so the released
  version finds more on those apps ([method and every number](benchmark/holdout-4.md)). The released 1.0.0, on
  twelve further apps: 21 of 96 on eight small ones, 21 of 185 on four large ones ([method](benchmark/holdout-5.md)).
- **With an agent, repeated.** On six of those twelve apps an agent with 1.0.0 ran three times each: 156 to 159 of 171 listed holes per
  run. Planted holes are made to be found, so expect less on a real product. No run without Guardmeerkat was made there, and a
  later change to the questions showed no measurable difference.
- **Containers, cloud files and dependencies are covered lightly.** `IC` rules are a short list of launch-day mistakes and `deps`
  asks one database. For operating system packages inside an image and full cloud policies use Trivy or Checkov, and
  `gitleaks` for a deeper secret sweep.
- **One reviewer** checked the benchmark results, by reading code only.

For anything that handles money or health data, get a professional review as well.

## Contributing

New rule ideas are welcome, especially with a real-world example. Every rule needs a vulnerable case and a
clean case in `tests/test_scan.py`. Run the tests with:

```bash
python3 -m unittest discover -s tests
```

## License

MIT
