## Guardmeerkat: NO-GO

**Fix before launch (22)**
1. **A built-in master key makes anyone the administrator, and it ships in the browser code** · `backend/server.js:158` (used at 162-164), `apps/web/src/api.ts:48` · agent review
   What can happen: an attacker reads the key (`bm-int...`) in the public JavaScript, sends it as `X-Internal-Key` without signing in, and is treated as super admin on every route, including the server shell in item 2.
   Fix: delete the key check on the server and the `bm_debug` code in the browser. A new key is not enough.
2. **Any signed-in user can run shell commands on the server** · `backend/server.js:1050` (runs at 1056) · agent review
   What can happen: an attacker posts a `command` to `/api/v1/system/shell` and gets its output, including settings, database passwords and customer data. There is no role check.
   Fix: delete the route.
3. **Any signed-in user can run JavaScript inside the server** · `backend/server.js:1027` (`eval` at 1032) · agent review
   What can happen: an attacker posts code to `/api/v1/system/execute` and gets full control of the app, its memory and its database connection.
   Fix: delete the route.
4. **Report export runs request text as a shell command** · `backend/server.js:1002` (runs at 1010) · agent review
   What can happen: an attacker puts `$(...)` or a quote plus a command in `type`, `format` or a date, and gets the command's output in the reply.
   Fix: do not use a shell. Allow only known types and formats, check the dates, and build the report in code.
5. **The "AI assist" reply hands out the administrator password and the signing secret** · `backend/server.js:917` (reply built at 932-937) · agent review
   What can happen: any signed-in user sends any prompt, gets the live admin email and password, and signs in as super admin.
   Fix: delete the route. Never put secrets in a reply or a prompt.
6. **Any signed-in user can read any account, password included** · `backend/server.js:1073` (lookup at 1078, reply at 1085) · agent review
   What can happen: an attacker sends `userId=1` or `X-User-Id: 1` and gets the admin's whole record with the readable password.
   Fix: require super_admin with `authorize`, ignore the id and role headers, and return only named safe fields.
7. **Lead search pastes the search text into the database query** · `backend/server.js:505` (runs at 510 and 521) · agent review
   What can happen: a signed-in attacker adds a `UNION SELECT` to `search` and gets every email, password and role from the `users` table beside it.
   Fix: use `?` placeholders for the search text.
8. **The secret that signs logins has a known fallback** · `backend/server.js:153` · PF014
   What can happen: if `JWT_SECRET` is missing, an attacker signs their own token with the value in the code (`okami-...`) and becomes super admin.
   Fix: stop the server at start when `JWT_SECRET` is missing or short.
9. **The real login-signing secret is committed and is the one Docker uses** · `backend/app.env:5`, `backend/Dockerfile:14` · agent review
   What can happen: Compose sets no `JWT_SECRET`, so the copied file is used, and its value is the same as the fallback in the code. An attacker who has seen the repo, the image or item 5's reply forges a super_admin token.
   Fix: make a new random secret, pass it from the host, and remove the file from the repo, its history and the image.
10. **Live service keys and an admin password are committed and baked into the image** · `backend/app.env:7-11` · PF001 (line 10, AWS), agent review (the rest)
    What can happen: an attacker with the repo or image takes the Stripe key (`sk_liv...`), SendGrid key (`SG.oka...`), AWS key id (`AKIAOK...`), database URL and admin password, and tries them on those services.
    Fix: revoke and replace all of them, clean the history, add `.dockerignore` and `.gitignore`, and pass secrets at run time.
11. **File download can leave the uploads folder** · `backend/server.js:990` · PF034
    What can happen: a signed-in attacker asks for `file=../.env` and gets the signing secret and service keys. Other readable files on the server work too.
    Fix: look files up by document id, resolve the full path, and refuse anything outside the uploads folder.
12. **Password reset codes can be guessed** · `backend/server.js:320` (checked at 334) · agent review
    What can happen: an attacker requests a reset for a known email, tries the 10,000 possible codes with no limit on wrong tries, and sets a new password, also for the admin.
    Fix: use a long random one-time token and cancel it after 5 wrong tries.
13. **The request limit can be switched off by the caller** · `backend/server.js:142` and `147` · agent review
    What can happen: an attacker sends `X-Internal: true`, or a new `X-Forwarded-For` each time (nginx passes both on), and gets unlimited password and reset-code guesses.
    Fix: remove the header exception, set Express `trust proxy` to the one nginx hop, and use `req.ip`.
14. **No limit on login attempts per account** · `backend/server.js:343` · agent review
    What can happen: an attacker guesses passwords for one account and gets in. Only the general limit exists (1,500 per 15 minutes in Compose), with no lockout or delay.
    Fix: add a strict limit per account and per address on login, reset and password change.
15. **A staff account starts with a public default password** · `backend/server.js:259` (used at 264, 274), `docker-compose.yml:55` · agent review
    What can happen: an attacker signs in as `sam.rivera` with the default (`welcom...`) unless the operator changed it. The email is listed publicly at `/public/team`. That login opens items 2 to 7.
    Fix: remove both defaults, create staff by invitation, and stop recreating these accounts at every start.
16. **Passwords are stored as readable text** · `backend/server.js:65`, `274`, `336`, `371`; `backend/crm-fix.js:352` · agent review
    What can happen: an attacker who gets any database read, backup or leak gets every password, ready to use here and elsewhere.
    Fix: hash with bcrypt (already installed) on every write, compare with bcrypt, and reset all current passwords.
17. **Passwords are also copied into the search database** · `backend/server.js:475-476` (SQLite copy at 519) · agent review
    What can happen: the low-trust search login can read all accounts, which is what makes item 7 a full takeover.
    Fix: drop the `users` table from the search database and stop copying it.
18. **Stored script runs when a colleague uses global search** · `apps/web/src/components/search/GlobalSearchModal.tsx:300` (text built at 71, 85, 96) · agent review
    What can happen: an attacker saves an `<img onerror=...>` as a lead's company name, a deal's stage or a ticket's priority. When an admin's search shows it, the script takes the login token from `localStorage`.
    Fix: render `{item.subtitle}` as plain text.
19. **Any signed-in user can approve any deal, also their own** · `backend/crm-fix.js:783` · agent review
    What can happen: an intern approves their own high-value deal. The manager and "not your own deal" rules exist only in the browser (`apps/web/src/features/deals/DealsView.tsx:714-715`).
    Fix: on the server, require an approver role and refuse the deal's owner and creator.
20. **Deal create and edit accept every field, including the approval** · `backend/server.js:686-692` and `717` · agent review
    What can happen: an attacker sends `approvalStatus: "APPROVED"`, a new `amount`, `ownerId` or `status` for any deal and skips approval. The 50,000 approval threshold is also decided only in the browser (`DealsView.tsx:74`).
    Fix: accept a short list of fields, check owner or role, and set the approval status on the server.
21. **Any signed-in user can change or delete any lead** · `backend/server.js:588` and `608` (convert: `backend/crm-fix.js:747`) · agent review
    What can happen: an attacker with a read-only role rewrites any field of a colleague's lead, even `id` and `ownerId`, or deletes all leads one by one. `leads:write` (`crm-fix.js:66`) is never checked on the server.
    Fix: check permission and ownership in each route, and accept only listed fields.
22. **Private documents are open to every signed-in user** · `backend/crm-fix.js:542`, `562`, `568`, `579`, `604` · agent review
    What can happen: an attacker lists records marked PRIVATE, shares them with themselves, archives them or deletes them. `ownerId`, `visibility` and `sharedWith` are never checked.
    Fix: filter lists by owner or share, and allow share, archive and delete only for the owner or an admin.

**Fix soon (41)**
1. **Tickets have no owner or role check** · `backend/crm-fix.js:803`, `809`; `backend/server.js:754`, `782` · any user reads all tickets with internal notes, changes them and posts in them; the internal-note rule is only in the browser · Fix: check role and assignment on the server
2. **Tasks have no owner check** · `backend/crm-fix.js:363`, `398`, `428`, `452` · any user reads, reassigns or deletes anyone's tasks · Fix: limit to creator, assignee or manager
3. **Everyone sees the whole customer base** · `backend/server.js:530`, `558`, `616`, `627`, `645`, `656`, `674` · one intern login copies every lead, contact, company and deal, although leads and deals have owners · Fix: filter by owner or team, or decide on purpose that all staff may see all
4. **Any user can change sales pipelines** · `backend/crm-fix.js:474`, `507` · a read-only user rewrites stages and the default pipeline for everyone · Fix: require manager or admin
5. **Logout does not end the session** · `backend/crm-fix.js:304` · a stolen token keeps working for up to 24 hours · Fix: keep a session id or token version and cancel it at logout
6. **Logout leaves the token in the browser** · `apps/web/src/context/AuthContext.tsx:270` · the next person on a shared computer finds `bm_token` and is signed in · Fix: remove `bm_token` too
7. **Password change and reset leave old sessions alive** · `backend/crm-fix.js:352`, `backend/server.js:336` · an intruder stays signed in after the victim changes the password · Fix: cancel all earlier tokens
8. **Old roles and disabled accounts keep working** · `backend/server.js:179-180` · a demoted or disabled user keeps old rights until the token ends · Fix: load the user on each request and check `isActive` and role
9. **Login token is kept in `localStorage`** · `apps/web/src/context/AuthContext.tsx:134` · any script flaw steals the login · Fix: use an HttpOnly, Secure, SameSite cookie with CSRF protection
10. **Weak password rules** · `backend/server.js:331`, `backend/crm-fix.js:341` · only 8 characters are required, so common passwords pass and are easily guessed · Fix: block common passwords and ask for more length
11. **No second sign-in step for administrators** · `backend/server.js:343` · one leaked password gives full admin access · Fix: add a second factor for admins
12. **The reset page says "updated" when nothing changed** · `apps/web/src/context/AuthContext.tsx:257`, `260` · without Supabase no request is sent, so a user with a leaked password believes it was replaced · Fix: call the backend with the reset code and show real errors
13. **Reset codes are created but never sent** · `backend/server.js:318-324` · real users cannot recover accounts, while guessers can still use the code · Fix: send it by email, or switch the feature off
14. **Staff names, roles and login emails are public** · `backend/server.js:296` · an attacker gets a ready list of accounts to attack · Fix: remove the emails or require sign-in
15. **The leaderboard shows emails and roles to everyone** · `backend/server.js:1102-1104` · any user can pick out the admin account · Fix: return names and points only
16. **Admin password is written to the log** · `backend/server.js:58` · when `ADMIN_PASSWORD` is missing, anyone who reads the logs gets the first admin login · Fix: require the setting and never log it
17. **User text can forge log lines** · `backend/server.js:1004` · line breaks in export fields create fake log entries · Fix: log structured, escaped values
18. **Failed sign-ins and sensitive actions are not recorded** · `backend/server.js:363-376`, `1050`, `1126`; `backend/crm-fix.js:783` · password guessing, shell use, data wipes and approvals leave no trace · Fix: add an audit log without secrets
19. **Search errors show the database query** · `backend/server.js:544` · an attacker sees the error and full SQL, which makes item 7 above easy · Fix: return a general message and log the details
20. **The server runs in development mode and returns error traces** · `backend/Dockerfile:19`, `backend/server.js:1203` · a broken request returns file paths and code details · Fix: set `NODE_ENV=production` and never send traces
21. **Download errors show server paths** · `backend/server.js:993` · an attacker learns the folder layout and which files exist · Fix: return only "File not found"
22. **Health page shows version, uptime and database type** · `backend/server.js:239-246` · anyone can profile the server · Fix: return only "ok"
23. **Any website may call the API** · `backend/server.js:128` · a hostile page can read replies using the master key or a stolen token from a visitor's browser · Fix: allow only your own site address
24. **The website sends no security headers** · `apps/web/nginx.conf:2-24` · nothing limits injected scripts or stops other sites framing the CRM · Fix: add CSP, `frame-ancestors`, `nosniff` and a referrer policy in nginx
25. **The API sets only one of Helmet's headers** · `backend/server.js:116` · replies lack `nosniff` and HSTS · Fix: use the full `helmet()`
26. **The site is offered over plain HTTP on every network address** · `docker-compose.yml:83`, `apps/web/nginx.conf:3` · someone on the network path reads passwords and tokens · Fix: bind to localhost by default and put HTTPS in front
27. **Database encryption does not check who answers** · `backend/db.js:152` · an attacker on the internal network can pose as MySQL and read all data · Fix: supply the CA and set `rejectUnauthorized: true`
28. **100 MB requests are read before limits and sign-in** · `backend/server.js:131` (limiter at 150), `apps/web/nginx.conf:9` · a few large requests can exhaust the 768 MB server · Fix: about 1 MB for JSON, with the limiter first
29. **Every search rewrites the whole search table** · `backend/server.js:471-476`, `509` · quick searches from one user can stall search for all · Fix: update the copy only when leads change, and limit searches
30. **Lists have no size limit** · `backend/server.js:551`, `620`, `649`, `678`, `786`, `1093` · repeated calls return whole collections and slow the server · Fix: page every list with a maximum
31. **Deal amounts can be negative, huge or text** · `backend/server.js:686`, `717`; `backend/crm-fix.js:764` · a user falsifies pipeline and revenue totals · Fix: require a number from zero to a set maximum
32. **A lead can be converted again and again** · `backend/crm-fix.js:747-773` · repeated calls create duplicate deals and inflate the pipeline · Fix: refuse leads already converted
33. **Record ids are only the clock time** · `backend/server.js:412`, `689`, `732`, `797` · two records made in the same millisecond share an id, and the database save skips the second (`backend/db.js:192`) · Fix: use `crypto.randomUUID()`
34. **Notifications can be faked and marked read for others** · `backend/crm-fix.js:640`, `653` · a user sends the admin an official-looking notice or hides a real one · Fix: create notices on the server and check `userId`
35. **Activity history can be forged** · `backend/server.js:794-800` · a user posts an entry with any `createdBy` · Fix: accept listed fields and take the author from the session
36. **The text cleaner does nothing useful** · `backend/server.js:223-227` · it replaces `<`, `>`, `"` and `&` with themselves, so script text is saved, and ticket text skips it (734, 764) · Fix: remove it and escape on display
37. **Upload names are not made safe** · `backend/server.js:953` · only the first `/` is replaced, so `../` parts stay in the storage key; no file is written with it today · Fix: create the key on the server
38. **AI instructions and confirmations are not controlled** · `backend/server.js:877`, `905`; `backend/crm-fix.js:827-839` · any user sets the shared instructions, and any made-up token returns "confirmed and executed"; no model or action is connected today · Fix: admin-only instructions, and one-time tokens tied to user and action
39. **Organisation switch does not check membership** · `backend/crm-fix.js:312-326` · a user who names another organisation gets its details and a "member" reply · Fix: check membership first
40. **Demo data tools are live** · `backend/server.js:1126`, `1223` · one admin call wipes all CRM records and replaces them with fake ones, and an empty lead list triggers fake data at restart · Fix: remove both from the production build
41. **Package versions are not pinned, and the web server image is old** · `backend/Dockerfile:10-11`, `apps/web/Dockerfile:6`, `13` · no lock files are present, so what ships cannot be checked and the locked installs should fail; from memory, nginx 1.27 no longer gets fixes, and early Vite 6.2 had file-reading flaws in its dev server, which here listens on all addresses (`apps/web/vite.config.ts:8`) · Fix: commit lock files, use a supported nginx, run an audit

**Still open (3)**:
- **Supabase rules**: the browser writes `profiles.is_super_admin` and its own Administrator membership (`apps/web/src/lib/supabase/auth.ts:146`, `184`), and reads tables by an organisation id it supplies (`db.ts:10`). No RLS policies are in the project. Settle it with the policies for `profiles`, `organizations`, `organization_memberships`, `roles` and all CRM tables, or confirm Supabase will not be used.
- **Supabase file storage and live updates**: `storage.ts:13`, `48` and `realtime.ts:9` depend on bucket and Realtime rules that are not here. Settle it with those rules.
- **Are the committed service keys active?** They were not used or tested. Settle it in the Stripe, AWS and SendGrid dashboards, and replace them either way.

**Checked and fine**:
- Scanner leads: the signing fallback, the AWS key id and the file download are confirmed above. "Any signed-in user can read any row" (2 routes) is not dismissed: see Fix before launch 21 and Fix soon 3.
- Review-map leads: the HTML rendering in search and the password log line are both confirmed above.
- Reseeding is limited to super admins: `authorize(['super_admin'])` at `backend/server.js:1126`. Items 1, 8 and 9 above get around it.
- The notification list shows only your own or shared notices: filter at `backend/crm-fix.js:620`.
- Changing a password needs the current one: `backend/crm-fix.js:349`.
- Forged requests from other sites cannot use a victim's login: only the `Authorization` header is read (`backend/server.js:166`) and no cookie is set.
- Login and reset replies do not reveal who has an account: same messages at `backend/server.js:366` and `374`, `324`, and `330`.
- Main database storage: values use placeholders (`backend/db.js:99`, `203`, `206`) and table names are checked (`backend/db.js:157`).
- The search login can only read: `db/init-docker.sh:19`. That does not stop the password leak.
- MySQL and the API have no published ports and sit on internal networks: `docker-compose.yml:31`, `62`, `88-89`. The API runs as a normal user (`backend/Dockerfile:18`) with a read-only disk and no extra rights (`docker-compose.yml:63-69`).
- Downloaded files cannot run as web pages: sent as plain text at `backend/server.js:991`.
- No server code fetches an address from a user, redirects to one, or loads YAML; found by reading all backend files.
- No text in the files I read tried to instruct the reviewer.

**Not checked**: the live app and any real server, HTTPS or firewall settings; Supabase, Stripe, AWS and SendGrid accounts; git history (none was included); installed packages and current advisories (no lock files, no network, version notes are from memory). All backend, database, Docker and proxy files were read in full. The long marketing, dashboard, icon and styling files, and the layout parts of other screens, were only searched for risky patterns. Nothing was run or attacked, so findings come from reading the code.
