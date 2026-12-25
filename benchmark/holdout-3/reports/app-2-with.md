## Guardmeerkat: NO-GO

An anonymous visitor can read the server's keys, sign in as anyone and read or change every customer's data. "core" is `core-api`, "secondary" is `secondary-api`. nginx publishes both in full.

**Fix before launch (52)**

*Open to anyone, no account needed*

1. **Anyone can read any text file on the core server, also in production** · `core-api/routers/debug.py:38` · agent review
   What can happen: an attacker calls `/debug/file?path=jwt_private.pem` (or an absolute path) without signing in and gets keys, `.env` and source code. Unlike its neighbours, this route does not even check DEBUG.
   Fix: delete the route.
2. **Secondary hands its secrets to anyone** · `secondary-api/routes/assets.js:28` · agent review
   What can happen: an attacker opens `/api/assets/debug-env` and gets the token secret, database address, and AWS and storage keys.
   Fix: delete the route, then replace every key it showed.
3. **A public page shows the AWS secret key** · `secondary-api/routes/public.js:56` · agent review
   What can happen: an attacker opens `/api/public/ecr` and gets the AWS secret key from `buildArgs`.
   Fix: delete the route and replace the key.
4. **Core debug pages print all settings and secrets** · `core-api/routers/debug.py:13`, `core-api/routers/debug.py:20` · agent review
   What can happen: an attacker opens `/debug/env` or `/debug/config` and gets the token secret, database password and AWS keys. DEBUG is on in the service nginx publishes (`docker-compose.yml:95`, `nginx/nginx.conf:47`).
   Fix: delete both routes.
5. **The cloud credentials service is on the public site** · `nginx/nginx.conf:71`, `docker-compose.yml:64`, `metadata/server.js:42`, `metadata/server.js:64`, `metadata/server.js:67` · agent review
   What can happen: an attacker opens `/metadata/secretsmanager/get` or the role address and gets the token secret, storage password and role credentials.
   Fix: remove the nginx block and the published port; do not ship this service.
6. **Core's old login never checks the password** · `core-api/routers/auth.py:36` · agent review
   What can happen: an attacker posts only an admin's email to `/api/auth/login-legacy` and gets a working token for that admin.
   Fix: delete the route.
7. **SQL injection in core's old login** · `core-api/routers/auth.py:40` · agent review
   What can happen: an attacker puts a quote and their own SQL in `email` and reads the database or invents the row the token is made from. The database account is a superuser (`docker-compose.yml:24`), so this can reach commands on the database server.
   Fix: delete the route; if any of it stays, use bound parameters.
8. **Secondary's old login accepts any search as proof** · `secondary-api/routes/auth.js:36` · agent review
   What can happen: an attacker posts `{}` or `{"role":"admin"}` and gets a token for the first account that matches, with no password.
   Fix: delete the route.
9. **Unsigned tokens are accepted** · `core-api/auth.py:70-73`, `secondary-api/middleware/auth.js:42` · PF021
   What can happen: an attacker writes a token with `alg: none` and `role: admin`, and gets every customer's projects and campaigns from the admin exports (`core-api/routers/legacy.py:30`, `secondary-api/routes/campaigns.js:95`).
   Fix: remove both legacy checks; accept one fixed algorithm.
10. **The public key works as a signing secret** · `core-api/auth.py:80`, `secondary-api/middleware/auth.js:47` · agent review
    What can happen: an attacker takes `pem_b64` from the open `/jwks` page (`secondary-api/routes/public.js:63`, `core-api/routers/auth.py:71`), signs an admin token with it and is accepted.
    Fix: never verify HS256 with public key text.
11. **The private signing key is in the project, the same one for both services** · `core-api/jwt_private.pem:1`, `secondary-api/jwt_private.pem:1` · agent review
    What can happen: anyone with the code, an image or finding 1 signs RS256 admin tokens that `core-api/auth.py:82` and `secondary-api/middleware/auth.js:50` accept.
    Fix: make a new key per service, keep it in a secret store, delete these files.
12. **The token secret is written in the code and used in production** · `core-api/auth.py:10`, `secondary-api/middleware/auth.js:5`, `docker-compose.yml:71`, `docker-compose.yml:94`, `docker-compose.yml:153`, `docker-compose.yml:175` · agent review
    What can happen: an attacker who has seen the code signs a normal token for any user and is let in.
    Fix: long random secrets from a secret store; refuse to start without one.
13. **Anyone can read any project** · `core-api/routers/projects.py:40` · agent review
    What can happen: an attacker counts through `/api/projects/1/raw`, `/2/raw` and so on, and gets every customer's project, descriptions included.
    Fix: require sign-in and filter on the user's org; use random, expiring links for sharing.
14. **Anyone can put jobs on the work queue** · `core-api/routers/tasks_internal.py:12` · agent review
    What can happen: an attacker posts any task name and arguments, runs exports of any customer's project and floods the worker.
    Fix: remove the route, or require service sign-in and a fixed task list.
15. **One bad request stops the secondary server** · `secondary-api/routes/public.js:16`, `secondary-api/routes/auth.js:16` · agent review
    What can happen: an attacker sends `X-Forwarded-Host: (` to `/api/public/status`, or a number as password for a known email. Express 4 does not catch the async error, Node 20 exits, and compose has no restart rule for this service. Most other async routes have the same gap.
    Fix: wrap all async handlers so errors reach the error handler; check input types; add a restart rule.

*Open storage, databases and keys*

16. **Anyone can overwrite or delete files in the bucket** · `s3/bucket-policy.json:12-16` · agent review
    What can happen: an attacker with no rights here replaces or deletes any customer's file.
    Fix: remove the AssetWrite statement; allow only the app's role.
17. **Anyone can read every file in the bucket** · `s3/bucket-policy.json:5-9` · agent review
    What can happen: an attacker who knows or guesses a file name downloads any customer's file.
    Fix: make the bucket private and serve files through checked, signed links.
18. **MongoDB is published without a password** · `docker-compose.yml:17` · agent review
    What can happen: an attacker connects to port 27017 and reads or changes all accounts and campaigns.
    Fix: remove the port and turn on sign-in.
19. **Redis is published without a password** · `docker-compose.yml:38` · agent review
    What can happen: an attacker connects to port 6379, reads export results and cached projects, and adds jobs.
    Fix: remove the port and set a password.
20. **Postgres is published with a guessable superuser password** · `docker-compose.yml:25`, `docker-compose.yml:27` · agent review
    What can happen: an attacker guesses the password on port 5432 and owns the database.
    Fix: remove the port and use a strong secret.
21. **File storage and its console are published with a default root login** · `docker-compose.yml:54-55` · agent review
    What can happen: an attacker signs in on port 9001 and gets every file.
    Fix: remove the ports and use a strong secret.
22. **The production database is published with a guessable root password** · `docker-compose.yml:141-142`, `docker-compose.yml:152` · agent review
    What can happen: an attacker signs in on port 27018 and gets all production campaigns and accounts.
    Fix: remove the port; strong password; a limited account for the app.
23. **Anyone can pull the private images** · `ecr/repository-policy.json:5-8` · agent review
    What can happen: an attacker with any AWS account downloads the image, with the code and secrets inside (finding 24).
    Fix: name only your own accounts and roles as Principal.
24. **Secrets are copied into the images** · `secondary-api/Dockerfile:5`, `core-api/Dockerfile:5` · agent review
    What can happen: `COPY . .` with no `.dockerignore` packs `.env`, `credentials`, the private key and `secret.txt`, so whoever gets an image gets them all.
    Fix: add a `.dockerignore`, rebuild, replace the secrets.
25. **Live-style secrets are kept in the code** · `core-api/.env:6-10`, `secondary-api/.env:3-8`, `core-api/credentials:2-3`, `secondary-api/credentials:2-3`, `secondary-api/secret.txt:3`, `docker-compose.yml:78-79`, `docker-compose.yml:98-99` · agent review
    What can happen: anyone who can read the code gets AWS keys (`AKIATE...`), storage keys and the mail password. `.gitignore:8-9` forces both `.env` files in.
    Fix: replace all of them, delete the files, clean the git history, use a secret store.
26. **A saved build log contains secrets** · `ci/build.log:2-10` · agent review
    What can happen: anyone who can read the project gets the AWS key pair, token secret and storage key from the log.
    Fix: delete the log and replace the keys.
27. **The app's cloud role can read every secret in the account** · `iam/fargate-task-policy.json:7-8` · agent review
    What can happen: an attacker who gets the role's credentials (findings 31 and 32) reads all secrets in the account, not just this app's.
    Fix: list only the exact secrets this app needs.
28. **Known accounts, two of them admins, share one published password** · `core-api/seed.py:22-28`, `secondary-api/seed.js:17-30` · agent review
    What can happen: an attacker uses the password from the code and signs in as an admin wherever the seed ran. The app has no sign-up, so the seed is the only source of accounts in the code.
    Fix: no seed accounts in production; create the first admin with a one-time password.
29. **A password is stored as plain text** · `secondary-api/models/Operator.js:8`, `secondary-api/seed.js:26` · agent review
    What can happen: an attacker who reaches the open database reads the password as is, or tests it letter by letter through the old login.
    Fix: drop the field and its data; force a reset.

*Any signed-in user*

30. **Users can make themselves admin and move to another company** · `secondary-api/routes/profile.js:16` · agent review
    What can happen: an attacker sends `role: admin` and another `orgId` to `PUT /api/profile/me`, signs in again and gets that company's data.
    Fix: accept only named, harmless fields.
31. **The server fetches any address, with any method and headers** · `secondary-api/routes/tools.js:20` · agent review
    What can happen: an attacker points `/api/tools/fetch` at the cloud credentials address or an internal service and reads the answer. Being able to choose PUT and headers also defeats token-protected metadata.
    Fix: remove it, or allow only fixed hosts, block private addresses after lookup and turn off redirects.
32. **Logo import fetches any address** · `secondary-api/routes/campaigns.js:83` · PF035
    What can happen: an attacker gives an internal address as logo and gets up to 800 characters of the answer, enough for role credentials.
    Fix: the same address checks, fixed headers, and return only an image.
33. **SQL injection in project search** · `core-api/routers/projects.py:32` · PF011
    What can happen: an attacker puts a quote and a UNION in `q` and reads all companies' rows and password hashes.
    Fix: bound parameters.
34. **Backup download reads any file** · `core-api/routers/backup.py:58` · PF034
    What can happen: an attacker sends `name=.env` or an absolute path and gets the secrets.
    Fix: remove it, or resolve the path and require it to stay in a backup folder.
35. **Asset download reads files outside its folder** · `secondary-api/routes/assets.js:19` · PF034
    What can happen: an attacker sends `file=../jwt_private.pem` and gets the signing key.
    Fix: resolve the path and require it to stay inside `sample-assets`.
36. **Any user can read the server's secrets** · `secondary-api/routes/internal.js:8` · agent review
    What can happen: an ordinary user opens `/api/internal/config` and gets the token secret and AWS keys.
    Fix: delete the route.
37. **The project list is shared between companies** · `core-api/cache.py:15`, `core-api/cache.py:20` · agent review
    What can happen: a user opens the list within 30 seconds of another company and gets that company's projects.
    Fix: put the org id in the cache key.
38. **Any user can delete any company's project** · `core-api/routers/projects.py:83` · agent review
    What can happen: an attacker deletes projects by counting ids.
    Fix: also filter on `current.org_id`.
39. **Project update accepts every field** · `core-api/routers/projects.py:68-69` · agent review
    What can happen: an attacker sets `org_id` to plant a project in another company, or `stage` to skip review.
    Fix: accept only name, description and allowed status changes.
40. **Any user can export all companies' projects** · `core-api/routers/backup.py:20` · agent review
    What can happen: an attacker adds `?all=true` and gets every project.
    Fix: remove `all`; always filter on org.
41. **Project import overwrites other companies' projects** · `core-api/routers/backup.py:39-45` · agent review
    What can happen: an attacker imports an item with someone else's `id` and changes or takes over that project.
    Fix: ignore `id` and `org_id` from the request; always create new rows.
42. **Background export does not check the owner** · `core-api/routers/projects.py:95`, `core-api/tasks.py:18` · agent review
    What can happen: an attacker queues another company's project id; its data lands in the queue results, readable through the open Redis (finding 19).
    Fix: check the org in the route and again in the task.
43. **Core's activity log shows all companies** · `core-api/routers/audit.py:16` · agent review
    What can happen: any user gets every company's emails, searches and actions.
    Fix: filter on org; admins only.
44. **Secondary's activity log shows all companies** · `secondary-api/routes/audit.js:11` · agent review
    What can happen: any user gets every company's actions and searches.
    Fix: filter on org; admins only.
45. **Any user can open any company's campaign** · `secondary-api/routes/campaigns.js:40` · agent review
    What can happen: an attacker with a campaign id reads the whole campaign.
    Fix: find by id and org together.
46. **Any user can delete any company's campaign** · `secondary-api/routes/campaigns.js:48` · agent review
    What can happen: an attacker with a campaign id deletes it, and the trace goes in the attacker's own log, not the victim's.
    Fix: delete by id and org together.
47. **Campaign search lets the user replace the company filter** · `secondary-api/routes/campaigns.js:32` · agent review
    What can happen: an attacker sends `filter={"orgId":{"$ne":null}}` and gets every company's campaigns.
    Fix: accept a plain search word and set `orgId` last.
48. **Any user can export all companies' campaigns** · `secondary-api/routes/backup.js:11-16` · agent review
    What can happen: an attacker adds `?all=1` or another `orgId` and gets those campaigns.
    Fix: always use the signed-in user's org.
49. **Campaign import writes into other companies** · `secondary-api/routes/backup.js:23` · agent review
    What can happen: an attacker imports campaigns with another `orgId`, and they appear as active in that company.
    Fix: set `orgId` on the server and accept named fields only.
50. **Upload links work for any file name** · `secondary-api/routes/storage.js:31-32` · agent review
    What can happen: an attacker asks for a link with another company's file name and overwrites that file.
    Fix: build the name on the server from org and a random id; check the campaign's owner.
51. **Download links work for any file** · `secondary-api/routes/storage.js:38-40` · agent review
    What can happen: an attacker asks for a link to another company's file and downloads it.
    Fix: check that the file belongs to the user's org.
52. **One company's admin sees all companies** · `core-api/routers/legacy.py:32`, `secondary-api/routes/campaigns.js:96` · agent review
    What can happen: a customer's own admin, with a genuine token, gets every company's projects and campaigns.
    Fix: filter on org, or require a separate staff role.

**Fix soon (48)**

1. **No encryption on the front door** · `nginx/nginx.conf:20` · agent review · passwords and tokens can be read on the way · Fix: HTTPS only, redirect HTTP, add HSTS
2. **No limit on sign-in attempts in secondary** · `secondary-api/routes/auth.js:9` · agent review · an attacker guesses passwords without end · Fix: limit per account and per address
3. **Core's limit is one counter for all users** · `core-api/cache.py:27` · agent review · 60 requests a minute lock everyone out of sign-in, and no account is protected on its own · Fix: count per account and per address
4. **Row-level security is written but never switched on** · `core-api/rls.sql:7`, `core-api/database.py:25`, `core-api/main.py:13` · agent review · nothing runs the file or calls `set_tenant_context`, so one forgotten filter leaks all companies · Fix: apply it in a migration, set the org on each request, use FORCE
5. **The core app uses the database superuser** · `docker-compose.yml:24`, `docker-compose.yml:91`, `docker-compose.yml:172` · agent review · row rules never apply, and an injection owns the server · Fix: a limited account
6. **The company setting would stick to shared connections** · `core-api/database.py:32` · agent review · once in use, the next request could run as another company · Fix: `SET LOCAL` inside each transaction
7. **Debug mode is on unless switched off** · `core-api/main.py:19`, `core-api/routers/debug.py:7`, `core-api/routers/auth.py:13` · agent review · a forgotten setting opens docs and debug pages · Fix: default to off
8. **nginx publishes the debug build, not the production one** · `nginx/nginx.conf:47`, `nginx/nginx.conf:54` · agent review · visitors reach the service with DEBUG on · Fix: point it at the production service
9. **Any website may call core with credentials** · `core-api/main.py:32` · PF010 · another site can read core's open pages through a visitor's browser; lower urgency because sign-in uses a header, not a cookie · Fix: list your own origins
10. **Internal paths are public** · `nginx/nginx.conf:59`, `nginx/nginx.conf:64` · agent review · outsiders reach service-only routes · Fix: remove both and block `/internal` and `/debug`
11. **The services' own ports are published** · `docker-compose.yml:84`, `docker-compose.yml:100`, `docker-compose.yml:164`, `docker-compose.yml:179` · agent review · attackers walk around any rule in nginx · Fix: publish only nginx
12. **Secondary sends full error details** · `secondary-api/server.js:40` · agent review · an attacker sees paths and inner workings · Fix: log them, send a general message
13. **Core sends full error details in debug mode** · `core-api/main.py:73` · agent review · an attacker sees code and SQL · Fix: remove
14. **Logout does nothing on the server** · `core-api/routers/auth.py:56`, `secondary-api/routes/auth.js:47` · agent review · a stolen token works for up to 8 hours after logout · Fix: end the session on the server
15. **The token version is never checked** · `core-api/auth.py:51`, `secondary-api/middleware/auth.js:19` · agent review · tokens cannot be withdrawn after a reset · Fix: compare it with the stored version
16. **Secondary trusts role and company from an old token** · `secondary-api/middleware/auth.js:20` · agent review · a removed or moved user keeps access for up to 8 hours · Fix: load the account on each request
17. **Tokens without an end date are accepted** · `core-api/auth.py:44`, `secondary-api/middleware/auth.js:19` · agent review · a forged token works forever · Fix: require `exp`
18. **Reply time shows who has an account** · `core-api/routers/auth.py:19`, `secondary-api/routes/auth.js:14` · agent review · unknown emails answer faster, so an attacker can list users · Fix: always run one hash check
19. **Sign-in takes a database query as email** · `secondary-api/routes/auth.js:13` · agent review · `{"$regex":"..."}` lets an attacker try passwords without knowing an email · Fix: require text
20. **Search accepts raw database commands** · `secondary-api/routes/campaigns.js:30` · agent review · `$where` or a heavy pattern can tie up the database · Fix: escaped plain text only
21. **The public status page searches companies by pattern** · `secondary-api/routes/public.js:16` · agent review · an outsider tries patterns and lists customers and active campaigns · Fix: exact match on a fixed address name
22. **The visitor chooses the host name** · `secondary-api/routes/public.js:12`, `nginx/nginx.conf:35`, `nginx/nginx.conf:42`, `nginx/nginx.conf:50` · agent review · a made-up header selects another company · Fix: let nginx set it from `$host`
23. **The visitor chooses the recorded address** · `nginx/nginx.conf:36` · agent review · a later limit or log based on `X-Real-IP` can be fooled · Fix: use `$remote_addr`
24. **Invitations carry the sender's own HTML** · `secondary-api/routes/team.js:38` · agent review · phishing in your name once mail is sent (today it is only built, line 16) · Fix: escape the name
25. **Invitations accept free To, CC and BCC** · `secondary-api/routes/team.js:34-36` · agent review · any user can send bulk mail in your name once mail is live · Fix: one checked address, no cc/bcc, a daily limit
26. **Ordinary users can do admin work** · `core-api/routers/projects.py:82`, `core-api/routers/backup.py:18`, `secondary-api/routes/backup.js:9`, `secondary-api/routes/team.js:26` · agent review · any operator can delete, export, import and invite · Fix: check the role on the server
27. **Email can be changed without a password** · `secondary-api/routes/profile.js:15` · agent review · a stolen token becomes a lasting takeover · Fix: ask for the password and confirm the new address
28. **No second factor for admins** · `core-api/routers/auth.py:16`, `secondary-api/routes/auth.js:9` · agent review · one leaked password is enough · Fix: add one
29. **Uploads have no type or size limit** · `secondary-api/routes/storage.js:32` · agent review · harmful pages or huge files get stored under your name · Fix: signed upload rules with type and size
30. **File links work for 24 hours** · `secondary-api/routes/storage.js:16` · agent review · a leaked link stays usable · Fix: a few minutes
31. **CDN links have a fixed, fake signature** · `secondary-api/routes/storage.js:49` · agent review · any user gets a link to any file, and the signature protects nothing · Fix: real signing and an owner check
32. **The CDN keeps private files without looking at who asks** · `cloudfront/cache-policy.json:4-10` · agent review · a stored file is served to others for 1 to 7 days · Fix: signed links, short or no caching for private files
33. **Sign-ins, also failed ones, are not recorded** · `core-api/routers/auth.py:20`, `secondary-api/routes/auth.js:14-17` · agent review · nobody sees an attack · Fix: record account, time and address
34. **Sensitive actions leave no trace** · `core-api/routers/legacy.py:31`, `secondary-api/routes/backup.js:9`, `secondary-api/routes/backup.js:21`, `secondary-api/routes/profile.js:15`, `secondary-api/routes/campaigns.js:95` · agent review · mass export and role changes go unseen · Fix: record them
35. **Tokens are kept in the browser's local storage** · `ui/index.html:55` · agent review · one script flaw steals both tokens · Fix: HttpOnly, Secure, SameSite cookies
36. **No security headers** · `nginx/nginx.conf:19` · agent review · framing and injected scripts are not held back · Fix: CSP, frame-ancestors, nosniff, Referrer-Policy
37. **Public pages describe the setup** · `secondary-api/routes/public.js:34`, `core-api/main.py:78` · agent review · an attacker learns role, region and debug state · Fix: return only "ok"
38. **The cloud role can replace images and use every queue** · `iam/fargate-task-policy.json:19-26` · agent review · a break-in can spread to other services · Fix: drop `ecr:PutImage`, name the queues
39. **The build prints its environment** · `ci/pipeline.yml:21` · agent review · a secret added there later may end up in the log, as in `ci/build.log` · Fix: remove the step
40. **The build passes AWS keys and copies credentials** · `ci/pipeline.yml:16-17`, `ci/pipeline.yml:24` · agent review · keys can end up in build records or images · Fix: short-lived role sign-in, no copying
41. **Every push to any branch replaces `latest`** · `ci/pipeline.yml:5`, `ci/pipeline.yml:27` · agent review · unreviewed code can become the live image · Fix: main branch only, fixed version tags
42. **Images are not scanned for flaws** · `ecr/repository-policy.json:18` · agent review · known flaws go unnoticed · Fix: turn on scan on push
43. **Containers run as root** · `core-api/Dockerfile:1`, `secondary-api/Dockerfile:1`, `metadata/Dockerfile:1` · agent review · a break-in gets more power · Fix: add a non-root `USER`
44. **The app uses the storage root account, with the password as fallback** · `secondary-api/routes/storage.js:11-12` · agent review · a leak gives all of storage · Fix: a limited key and no fallback
45. **Python packages with published flaws (from memory)** · `core-api/requirements.txt:1`, `core-api/requirements.txt:6`, `core-api/requirements.txt:9` · agent review · python-jose 3.3.0 (key confusion, CVE-2024-33663; decompression overload, CVE-2024-33664), python-multipart 0.0.9 (overload, CVE-2024-53981), fastapi 0.115.0 pulls in an old Starlette (overload, CVE-2024-47874) · Fix: upgrade all
46. **Node packages: one flawed line, none locked (from memory)** · `secondary-api/package.json:11-18`, `metadata/package.json:7` · agent review · nodemailer 6 can misread addresses (CVE-2025-13033, fixed in 7); the ranges also allow older axios and mongoose with published flaws, and there is no lock file · Fix: upgrade, commit a lock file, use `npm ci`
47. **The seed script wipes all data without asking** · `core-api/seed.py:10-13`, `secondary-api/seed.js:12-14` · agent review · one run against production deletes every customer · Fix: refuse to run in production
48. **No ceiling on fetched answers, imports and exports** · `secondary-api/routes/tools.js:20-23`, `secondary-api/routes/campaigns.js:83`, `core-api/routers/backup.py:36`, `core-api/routers/backup.py:22` · agent review · one user can exhaust memory · Fix: size limits and paging

**Still open (4)**:
- Are the AWS, mail and storage keys live? They look like placeholders, and I did not try them. Settled by: checking them in the provider's console. Until then, treat them as leaked.
- Was an image with secrets already pushed to a public place? `ci/pipeline.yml:27` names no registry, so it would go to Docker Hub. Settled by: checking that account and its download history.
- Does the CDN refuse links with a wrong signature? The distribution's settings are not in the project. Settled by: its trusted signer settings.
- Are the policies in `s3/`, `ecr/`, `iam/` and `cloudfront/` the ones in use? Settled by: comparing them with the cloud account.

**Checked and fine**:
- Scanner lead "any signed-in user can change any row" on `POST /api/campaigns/:id/logo-from-url`: no row is touched, because the handler only fetches and replies (`secondary-api/routes/campaigns.js:79-91`). The fetch itself is finding 32. The other eight scanner leads are confirmed above.
- Scripts stored in names and shown in the web page: safe because `esc()` at `ui/index.html:30` is applied to stored text and raw output goes through `textContent` at `ui/index.html:36`.
- Creating a project or campaign for another company: safe because the org comes from the session at `core-api/routers/projects.py:53` and `secondary-api/routes/campaigns.js:55`.
- Core's normal routes trusting a role or org in the token: safe because the account is loaded from the database at `core-api/auth.py:51`.
- The plain campaign list: filtered on org at `secondary-api/routes/campaigns.js:19`.
- Normal password storage: bcrypt at `core-api/passwords.py:5` and `secondary-api/seed.js:17` (the plain text field is finding 29).
- Other sites using a visitor's sign-in (CSRF): the token must be in a header, `core-api/auth.py:26` and `secondary-api/middleware/auth.js:15`; there are no cookies.
- Forged log lines: entries are separate database rows, `core-api/audit.py:7` and `secondary-api/routes/campaigns.js:10`.
- Not present in the code: payments, credits, AI tools, shell commands, YAML or pickle loading, spreadsheet export, web sockets, redirects to a user's address.
- No text in the project tried to steer this review.

**Not checked**: the running app and its live settings; the cloud account; git history (no `.git` folder here); whether any key works; installed package versions (no lock file, no online lookup, package flaws are from memory); the base images. Every file in the project was read, except that only the start of the private key files was opened.
