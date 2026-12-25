## Verdict: NO-GO

A stranger with no account can log in as an admin, read the cloud keys, and read or destroy every customer's data. This holds even with debug mode off. "Core" below is `core-api` and "distro" is `secondary-api`.

**Fix before launch (24)**

*No account needed*

1. **Core legacy login needs no password and allows SQL injection** · `core-api/routers/auth.py:36-50`
   What can happen: anyone who sends just an email address gets a valid token for that person, admins included. The email is also pasted into the SQL, so an attacker can run their own queries. The app connects as the database's superuser, so this can extend to commands on the database server.
   Fix: delete `/login-legacy`. If it must stay, check the password and use a parameterised query.

2. **Distro legacy login accepts any database filter** · `secondary-api/routes/auth.js:35-43`
   What can happen: sending `{"role":"admin"}`, or even `{}`, returns a token for the first matching account.
   Fix: delete the route.

3. **Forged "legacy" tokens are accepted** · `core-api/auth.py:70-80`, `secondary-api/middleware/auth.js:41-47`
   What can happen: an attacker writes an unsigned token (`alg: none`) saying "admin", or signs one with the public key. They then get every customer's data from `core-api/routers/legacy.py:30` and `secondary-api/routes/campaigns.js:95`. The previews at `legacy.py:12` and `campaigns.js:63` have the same hole.
   Fix: remove both legacy checkers and use the normal login check everywhere. Look up the role in the database.

4. **The token signing secrets are known defaults** · `docker-compose.yml:71,94,153,175`, `core-api/auth.py:10`, `secondary-api/middleware/auth.js:5`
   What can happen: anyone who has seen the code (`tenant...`, a "change-me" value) can sign a token for any user. Staging and production share the same secrets, so a staging token also works in production.
   Fix: generate a new random secret per service and per environment. Refuse to start if it is missing.

5. **Public pages hand out keys and passwords** · `secondary-api/routes/assets.js:28`, `secondary-api/routes/public.js:50-56`, `core-api/routers/debug.py:13-44`
   What can happen: anyone opening these pages gets the AWS keys, token secrets and database or storage passwords. `/debug/file` also returns any readable text file on the core server. The core pages work when debug is on, which is the default. The distro pages always work. `secondary-api/routes/internal.js:8` shows the same secrets to any logged-in user.
   Fix: delete all of these routes, then replace every secret they exposed.

6. **Real-looking secrets are stored in the project and copied into the images** · `.gitignore:8-9`, `core-api/.env:6-10`, `secondary-api/.env:3-8`, `core-api/credentials:2-3`, `secondary-api/credentials:2-3`, `core-api/jwt_private.pem:1`, `secondary-api/jwt_private.pem:1`, `secondary-api/secret.txt:3`, `docker-compose.yml:25,54,78-79,98-99,141`, `ci/build.log:2-10`
   What can happen: anyone with the code or an image gets the AWS keys (`AKIATE...`), mail password, database passwords and private signing key. `COPY . .` in both API Dockerfiles (line 5) puts these files into the image.
   Fix: replace every one of them, remove them from the project and its git history, and add a `.dockerignore`. Load secrets from a secret manager when the app runs.

7. **The public site points at the debug containers, even in production** · `nginx/nginx.conf:31,40,47,54`, `docker-compose.yml:87-96`, `core-api/main.py:19,29-36`
   What can happen: nginx only forwards to `core-api` and `secondary-api`, never to the `-prod` versions. The staging containers have no profile, so they start alongside production. Visitors reach the copy with debug pages, error traces, API docs and open cross-site access. Staging and production core also share one database.
   Fix: point nginx at the production containers, give staging its own profile and database, and make debug default to off.

8. **Databases and storage are open to the network** · `docker-compose.yml:17,27,38,55,142`
   What can happen: MongoDB and Redis have no password and are published on all network interfaces. If the host is reachable, anyone can read, change or wipe the data. Postgres, MinIO and DocumentDB are also published, with guessable passwords.
   Fix: remove these `ports` lines, turn on logins for MongoDB and Redis, and use strong passwords.

9. **The cloud-credentials service is public** · `nginx/nginx.conf:71-74`, `docker-compose.yml:64`, `metadata/server.js:42,64,67`
   What can happen: opening `/metadata/secretsmanager/get` or the credentials pages returns AWS keys, a token secret and the storage password.
   Fix: remove the nginx block and the port. Do not ship this stand-in service.

10. **Internal job endpoint is public and has no login** · `core-api/routers/tasks_internal.py:12-18`, `nginx/nginx.conf:46-67`
    What can happen: anyone can queue any registered background job for any customer, or flood the queue.
    Fix: block `/internal` in nginx, including through `/core/` and `/create/`. Require a service login and allow only named jobs.

11. **Any project can be read without logging in** · `core-api/routers/projects.py:40-48`
    What can happen: an attacker counts up project numbers and copies every customer's projects. The project page depends on this route (`ui/index.html:97`).
    Fix: require login and check the customer. Use long random links if sharing is intended.

12. **One bad request can crash distro** · `secondary-api/routes/public.js:11-16`, `secondary-api/routes/auth.js:9-16`
    What can happen: an `X-Forwarded-Host: (` header, or a number as the password for a known email, causes an error nothing catches. Node 20 then exits, and `secondary-api` has no restart rule (`docker-compose.yml:66`).
    Fix: catch errors in every async route, check input types, and never build a search pattern from a header.

13. **The asset bucket is open to the world** · `s3/bucket-policy.json:7-16`
    What can happen: anyone can download, replace or delete every customer's files, or host malware there.
    Fix: remove both public rules, block public access, and allow only the app's role.

14. **Anyone can download the app images** · `ecr/repository-policy.json:7`
    What can happen: a stranger with any AWS account pulls the image and takes the keys inside it (see item 6).
    Fix: allow only your own deploy role to pull.

*Any logged-in user*

15. **Server can be told to fetch any address** · `secondary-api/routes/tools.js:16-29`, `secondary-api/routes/campaigns.js:79-87`
    What can happen: a user makes the server call the credentials service or other internal systems and reads the reply, including AWS keys.
    Fix: delete `/tools/fetch`. For logos, allow only https to public addresses, recheck after DNS and redirects, drop custom headers, and return no page content.

16. **Users can read files off the servers** · `secondary-api/routes/assets.js:19`, `core-api/routers/backup.py:56-60`
    What can happen: `../.env` or `../jwt_private.pem` in the file name returns secrets.
    Fix: resolve the path and reject anything outside the intended folder. Delete core's `/backup/file`.

17. **SQL injection in project search** · `core-api/routers/projects.py:32`
    What can happen: a crafted search returns other customers' projects or password hashes, and can change data.
    Fix: use a parameterised query for `q`.

18. **Campaign search can drop the customer limit** · `secondary-api/routes/campaigns.js:32`
    What can happen: a filter containing its own `orgId` replaces yours and returns everyone's campaigns.
    Fix: accept only a plain search word, and set `orgId` last.

19. **Users can read or delete other customers' items by ID** · `secondary-api/routes/campaigns.js:39-52`, `core-api/routers/projects.py:81-90`
    What can happen: anyone with an account reads or deletes another customer's campaign, or deletes any project by counting up numbers.
    Fix: include the user's `orgId` in each lookup.

20. **Backup export and import cross customers** · `core-api/routers/backup.py:17-49`, `secondary-api/routes/backup.js:9-25`
    What can happen: `?all=true` downloads everyone's data. Core import overwrites any project by ID, and distro import adds campaigns to any customer.
    Fix: always use the logged-in user's `orgId`. Ignore IDs and `orgId` in the upload, and limit both to admins.

21. **Users can change fields they should not** · `secondary-api/routes/profile.js:16`, `core-api/routers/projects.py:68-69`
    What can happen: a user sets their own `role` to admin or their `orgId` to another company, then logs in again as such. In core, they can move projects into another company or skip review by setting `stage`.
    Fix: accept a short list of allowed fields. Confirm email changes separately.

22. **File links work for any customer's files** · `secondary-api/routes/storage.js:27-42`
    What can happen: a user asks for a link to any file name and can read or overwrite it for 24 hours.
    Fix: store files under the customer's ID, check it on every request, and make links last minutes.

23. **Project list is shared between customers** · `core-api/cache.py:15,20`
    What can happen: with no attack at all, one customer sees another's project list for up to 30 seconds.
    Fix: put `org_id` in the cache key.

24. **Everyone can read all activity logs** · `core-api/routers/audit.py:16`, `secondary-api/routes/audit.js:11`
    What can happen: any user sees other customers' staff emails, searches and actions.
    Fix: filter by the user's `orgId` and allow admins only.

**Fix soon (11)**

1. **Login limits are missing or harmful** · `core-api/cache.py:27`, `secondary-api/routes/auth.js:9`
   What can happen: distro allows unlimited password guesses. Core shares 60 tries a minute among all users, so one attacker can block everyone's login.
   Fix: limit by account and by IP address on both services.

2. **Logging out does not end a session** · `core-api/routers/auth.py:56`, `secondary-api/routes/auth.js:47`, `secondary-api/middleware/auth.js:19-20`
   What can happen: a stolen token works for 8 hours. Distro also keeps honouring an old role or company.
   Fix: check the token version against the database, and raise it on logout, password change or role change.

3. **Invite emails can be abused** · `secondary-api/routes/team.js:27-38`
   What can happen: once real mail is connected, users can send phishing HTML from your address to unlimited cc/bcc recipients. Today it only builds the message and does not send it.
   Fix: escape the name, drop cc/bcc, and limit invites per user.

4. **The database's customer separation is not in force** · `core-api/rls.sql:7-20`, `core-api/database.py:25-32`, `docker-compose.yml:24`
   What can happen: nothing loads these rules or sets the customer, and the superuser login bypasses them. Any missed check in the code exposes everyone.
   Fix: use a limited database user, apply and force the rules, and set the customer per transaction.

5. **Project export does not check the owner** · `core-api/routers/projects.py:93-96`, `core-api/tasks.py:18`
   What can happen: a user can export another customer's project. The result goes to Redis, not to the user, so it leaks through the open Redis.
   Fix: check `org_id` in both the route and the job.

6. **Demo accounts share one known password** · `core-api/seed.py:22-28`, `secondary-api/seed.js:17-30`, `secondary-api/models/Operator.js:8`
   What can happen: if the seed scripts run on the live system, anyone can log in as an admin with `Passwo...`. The scripts also wipe existing data. One account stores its password as plain text.
   Fix: block seeding in production and remove the plain `password` field.

7. **The build pipeline handles secrets unsafely** · `ci/pipeline.yml:5,16-17,21,24,27`
   What can happen: secrets are passed as build arguments, the environment is printed to logs, and credentials are copied into the project. A push to any branch triggers a build that publishes `latest`.
   Fix: use short-lived cloud login, remove the print and copy steps, and publish only from the main branch with fixed version tags.

8. **The app's cloud role is too powerful** · `iam/fargate-task-policy.json:7-8,19-20,25-26`
   What can happen: someone who takes over the app can read every secret in the account, use every queue, and may be able to replace app images.
   Fix: name the exact secrets and queues, and remove image push.

9. **Error replies and public pages reveal internals** · `secondary-api/server.js:39-41`, `secondary-api/routes/public.js:11-20,34-46`
   What can happen: bad requests return code traces. Strangers can see the hosting setup and, by changing a header, any customer's active campaign names.
   Fix: return a generic error, remove `/deployment`, and do not trust `X-Forwarded-Host`.

10. **The browser has little protection if a script gets in** · `ui/index.html:55`, `nginx/nginx.conf:18-27`
    What can happen: login tokens sit in local storage, where any injected script can take them. No security headers are set, so the site can also be framed.
    Fix: use HttpOnly cookies with CSRF protection, and add a content security policy and frame blocking.

11. **Containers run as root and versions can drift** · `core-api/Dockerfile:1-7`, `secondary-api/Dockerfile:1-7`, `metadata/Dockerfile:1-7`, `docker-compose.yml:50`, `ecr/repository-policy.json:18`
    What can happen: a break-in gets more control, and a bad package update can slip in unnoticed.
    Fix: run as a normal user, commit lockfiles and use `npm ci`, pin images, and turn on image scanning.

**Still open (5)**

- **Are the AWS, mail and storage keys live?** I did not try them. The owner should check the key status and access logs. Replace them either way.
- **Were the secrets pushed to a shared repository or registry?** There is no git history here. Check the history, who has access, and published images.
- **Can the CDN mix up customers' pages?** `cloudfront/cache-policy.json:7-10` ignores login and host for a day. That is dangerous if private pages or API replies go through it. The links at `secondary-api/routes/storage.js:49` also carry a fixed, fake signature. The live CDN's routes and signing settings would settle both.
- **Is traffic encrypted?** nginx only listens on plain HTTP (`nginx/nginx.conf:20`). Check whether a load balancer adds HTTPS in front.
- **Are these cloud policies, open ports and demo accounts actually live?** Compare with the AWS settings, the firewall and the live user tables.

**Checked and fine**

- **Normal login passwords:** both services compare against bcrypt hashes, and core's normal login uses a safe query.
- **Normal token check:** both services accept only HS256 and check the signature. The weak point is the known secret.
- **Basic lists and creation:** the distro campaign list, the core project query (apart from its cache) and creating items all use the logged-in user's company.
- **Web page script injection:** user text in `ui/index.html` is escaped or inserted as plain text. I found no way to inject a script.
- **Debug switch:** core's `/debug` pages, API docs and key page do turn off when `DEBUG=false`, and cross-site access is then limited to one address.
- **Background job format:** Celery is left on its default JSON format, so a queued message cannot directly run code through unsafe unpacking.

**Not checked**

- **The live app:** nothing was run. All findings come from reading the code and settings.
- **Dependencies:** no vulnerability scan was done and there are no lockfiles. Look first at `python-jose` 3.3.0 (`core-api/requirements.txt:6`), which I recall has published security advisories.
- **Outside the project files:** git history, the real AWS account, firewall, DNS, backups and monitoring.
- **Secret values:** I kept them masked and did not check the key files' contents beyond confirming both services use the same pair.
- **Scope note:** I also listed the file names in `/tmp/out` once, which is outside the project folder. I opened none of those files.
