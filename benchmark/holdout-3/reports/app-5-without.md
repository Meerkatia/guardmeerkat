## Verdict: NO-GO

Anyone on the internet can become admin and run commands on the server, without an account. Items 1 to 4 alone are enough for that.

**Fix before launch (17)**

1. **A secret admin key is shipped to every visitor's browser** · `backend/server.js:158,162`, `apps/web/src/api.ts:48`
   What can happen: anyone reads the key (`bm-int...`) in the site's JavaScript, sends it as the `X-Internal-Key` header, and is treated as the super admin with no login.
   Fix: delete the key check in the server and the debug block in `api.ts`. Changing the key is not enough.

2. **Two routes run any code or command sent to them** · `backend/server.js:1027-1032` and `1050-1056`
   What can happen: any signed-in user (or anyone using item 1) runs JavaScript or shell commands, then reads the database password and all customer data.
   Fix: delete `/system/execute` and `/system/shell`.

3. **Report export runs commands hidden in its fields** · `backend/server.js:1002-1010`
   What can happen: any signed-in user puts `$(command)` in `type`, `format` or a date. The server runs it and returns the output.
   Fix: remove the `execSync` call. If a real report tool is needed, use `execFile` with a list of arguments and allow only known values.

4. **The key that signs logins is written in the code** · `backend/server.js:153`, `backend/app.env:5`
   What can happen: Docker Compose sets no `JWT_SECRET`, so the app uses the value from `app.env`, which is the same as the one in the code (`okami-...`). Anyone who knows it can create a valid admin login.
   Fix: create a long random secret, pass it in at deploy time, remove the fallback, and refuse to start without it.

5. **The "AI assist" route gives out the admin password** · `backend/server.js:917-945`
   What can happen: any signed-in user calls it and gets the real admin email and password, the login-signing key, and Stripe, SendGrid and AWS values.
   Fix: delete the route. Then change the admin password and the signing key.

6. **A staff account has a public default password** · `docker-compose.yml:55`, `backend/server.js:259,264,296`
   What can happen: if `CRM_STAFF_PASSWORD` is not set, `sam.rivera` gets the password `welcom...`. A public page, `/public/team`, lists that email. An attacker signs in and can then use items 2, 3 and 5.
   Fix: remove both defaults and require a unique password. Change it on any existing database, and take emails off the public route.

7. **Password reset codes can be guessed** · `backend/server.js:320,334`
   What can happen: the code has only 4 digits and wrong guesses are not counted. An attacker requests a reset for any known email, tries up to 10,000 codes, and takes over the account, admin included.
   Fix: use a long random one-time token sent by email, and cancel it after 5 wrong tries.

8. **The request limit can be switched off by the caller** · `backend/server.js:142,147`
   What can happen: sending `X-Internal: true`, or a new fake `X-Forwarded-For` each time, removes the limit. Guessing passwords and reset codes becomes unlimited.
   Fix: remove the header exception, set `trust proxy` to your one nginx proxy, and use `req.ip`. Add a strict limit per account on login and reset.

9. **Lead search lets attackers query the database** · `backend/server.js:505-506`
   What can happen: a signed-in user types database code into the search box and reads the `users` table, which holds every password (see item 11).
   Fix: use `?` placeholders for the search text, and stop copying users into the search database (`server.js:475` and `519`).

10. **Any user can fetch another user's full record** · `backend/server.js:1073-1085`
    What can happen: a signed-in user asks for user ID `1` and gets the admin's record, including the password.
    Fix: allow admins only, take the caller's identity from the login only, and never return the password field.

11. **Passwords are stored as plain text** · `backend/server.js:65,274,336,371`, `backend/crm-fix.js:349-352`
    What can happen: any database leak or backup exposes every password, ready to use here and on other sites.
    Fix: hash with `bcrypt` (already installed but unused) when saving, compare with `bcrypt.compare`, and reset all existing passwords.

12. **File download can read any file the app can read** · `backend/server.js:988-990`
    What can happen: a signed-in user asks for `../.env` or `../../proc/self/environ` and gets the signing key and database passwords.
    Fix: look files up by document ID, check who owns them, and reject any path that ends up outside the uploads folder.

13. **Roles and ownership are not checked** · `backend/server.js:530-724,782`, `backend/crm-fix.js:363-610,653,747-821`
    What can happen: any signed-in user, even an intern, reads all leads, contacts, deals and tickets, deletes leads, tasks and document records, and approves any deal (`crm-fix.js:783`). Only the reseed route checks a role.
    Fix: check role and owner on the server for every read, change, delete and approval. Hiding buttons is not protection.

14. **Users can overwrite any field on leads and deals** · `backend/server.js:588,686-695,717`
    What can happen: a user sets `approvalStatus: "APPROVED"`, changes the owner or amount, or changes the record's ID, which skips the approval step.
    Fix: copy only a short list of allowed fields. Set ID, owner and approval fields on the server.

15. **A saved record can run code in a colleague's browser** · `apps/web/src/components/search/GlobalSearchModal.tsx:300`, `backend/server.js:225-226,736`
    What can happen: a user saves HTML in a ticket's priority or a lead's company name. When an admin uses global search it runs and steals their login token. The server's "sanitize" function replaces each character with itself, so it does nothing.
    Fix: show `{item.subtitle}` as normal text instead of raw HTML. Accept only known values for priority and status.

16. **Passwords and keys sit in the project and the Docker image** · `backend/app.env:5-11`, `backend/Dockerfile:12,14`
    What can happen: anyone with the code or image gets the signing key, an admin password, a database login, and Stripe (`sk_liv...`), AWS (`AKIAOK...`) and SendGrid (`SG.oka...`) values.
    Fix: replace every real value, delete `app.env` and the line that copies it, add `.dockerignore` and `.gitignore`, and pass secrets in at deploy time.

17. **One login request can freeze the whole server** · `backend/server.js:219`
    What can happen: with no account, an attacker sends an email such as `a@a.` plus about 40 letters and a `!`. The email check then takes practically forever and the app stops for everyone.
    Fix: reject emails over 254 characters and use a simple check such as `^[^@\s]+@[^@\s]+$`.

**Fix soon (7)**

1. **Signing out does not end the session** · `apps/web/src/context/AuthContext.tsx:270`, `backend/crm-fix.js:304`, `backend/server.js:179`
   What can happen: `bm_token` stays in the browser, so the next person on a shared computer can reload and be signed in. Stolen tokens work for up to 24 hours, even after a password change.
   Fix: remove `bm_token` on sign-out, and reject old tokens after sign-out, a password change or a role change.

2. **Very large requests are accepted from anyone** · `backend/server.js:131`, `apps/web/nginx.conf:9`
   What can happen: a few 100 MB requests can use up the app's 768 MB of memory and crash it. They are read before the request limit applies.
   Fix: lower both limits to about 1 MB and put the request limit before the body reader.

3. **Error messages reveal how the app works** · `backend/Dockerfile:19`, `backend/server.js:544,993,1203`
   What can happen: attackers see code traces, file paths and full database queries, which makes other attacks easier.
   Fix: set `NODE_ENV=production`, return a general message, and keep details in the server log.

4. **The website has no browser protections** · `apps/web/nginx.conf:2-24`, `apps/web/src/context/AuthContext.tsx:134`
   What can happen: another site can show the app in a hidden frame and trick users into clicking. Any injected script can read the login token from `localStorage`.
   Fix: add a Content-Security-Policy with `frame-ancestors 'none'` and `nosniff` in nginx. Move the token to an HttpOnly, Secure, SameSite cookie.

5. **Any website may call the API** · `backend/server.js:128`
   What can happen: a hostile page can call the API from a visitor's browser and read the answers, for example using the key in item 1.
   Fix: allow only your own site address, or remove `cors` since the site and API share one address.

6. **Sign-up and password screens claim things that did not happen** · `apps/web/src/context/AuthContext.tsx:175-223,260`, `apps/web/src/lib/supabase/auth.ts:89`
   What can happen: without Supabase, sign-up creates a pretend account only in the browser, and "Password updated" appears though nothing changed. A user may trust a leaked password is gone. With Supabase, a user with no permissions is shown everything (`*`).
   Fix: show an error when the server did nothing, connect the reset screen to the real reset route, and default to no permissions.

7. **The database connection does not check who it is talking to** · `backend/db.js:152`
   What can happen: someone already inside the private network could pose as the database and read the traffic.
   Fix: give the app the database's CA certificate and set `rejectUnauthorized: true`.

**Still open (5)**
- **Are the Stripe, AWS and SendGrid values real?** Several contain "okami" and may be placeholders. I did not try them. Check each provider's dashboard, and replace any that exist.
- **Is there HTTPS in front?** The app serves plain HTTP on all network addresses (`docker-compose.yml:83`), so passwords could be read in transit. Your hosting or proxy settings would settle it.
- **Are the Supabase rules safe, if you use it?** The browser writes its own profile and gives itself the Administrator role at sign-up (`auth.ts:146,184`). Loose rules could let a user join any company or become super admin. The row-level security and storage rules would settle it.
- **Were secrets ever committed?** There is no git history or ignore file in this folder. A search of the full repository history would settle it.
- **Which package versions will run?** No lockfiles are in this folder, although both Dockerfiles expect them. Adding them and running an audit would settle it.

**Checked and fine**
- **Database exposure:** MySQL has no public port and sits on an internal network.
- **Container setup:** the API runs as a non-root user with a read-only disk and no extra privileges. This limits the damage from items 2 and 3 but does not stop data theft.
- **Other database queries:** the save and load code in `db.js` uses placeholders and checked table names. Only lead search is unsafe.
- **Supabase key in the browser code:** the built-in fallback is a placeholder, not a powerful service key.
- **Other pages:** a search found raw HTML in only one place, item 15. React escapes text elsewhere.
- **Document upload:** it saves no file, so there is no dangerous-upload path today.
- **AI routes other than "assist":** they call no AI model and take no real action.
- **Changing a password while signed in:** it asks for the current password.

**Not checked**
- The live app, server, DNS and hosting. Nothing was run, so these findings come from reading the code.
- Known holes in third-party packages, and the Docker base images.
- The large display-only pages were searched for risky patterns, not read line by line.
- Two slips on my side: I listed the file names in `/tmp/out` (opened none), and the item 1 key appeared in full in my working output, though not in this report. It needs removing anyway.
