## Guardmeerkat: NO-GO

**Fix before launch (10)**
1. **The database master key is shipped to every browser** · `src/lib/supabase/browser.ts:11` (fed by `Dockerfile:16`, `compose.yaml:188`) · PF002, three scanner leads
   What can happen: a visitor opens a note page, copies the service role key out of the JavaScript, and reads, changes or deletes every row, file and account. No database rule applies to that key.
   Fix: Remove the variable from all three files. Upload through a server action that checks membership, or with a signed upload URL. Then change `JWT_SECRET`, reissue both keys and delete old images, because the key is in every build made so far.

2. **Anyone can make themselves owner of any organization** · `supabase/migrations/20261218090000_prelaunch_features.sql:71` · agent review
   What can happen: `set_member_role` runs with full rights, never checks who calls, and is never revoked from the public. An attacker calls it through the REST API with an organization id, their own user id and `owner`, and owns that organization. The owner check in `src/app/orgs/actions.ts:205` is simply skipped.
   Fix: Drop the function and update `memberships` as the signed-in user (an owner-only rule already exists). Or check inside it that the caller is an owner, refuse `owner`, only update existing members, and revoke it from `public` and `anon`.

3. **Support tickets are open to everyone** · `supabase/migrations/20261218090000_prelaunch_features.sql:53` (grant at `:62`) · PF004
   What can happen: anyone with the anon key, which is not a secret, reads every ticket with its e-mail address and message, and can edit or delete them all.
   Fix: Enable Row Level Security, revoke everything from `anon`, and allow only inserts where `user_id = auth.uid()`, with the e-mail taken from the account.

4. **Fake Stripe messages are accepted** · `src/app/api/stripe/webhook/route.ts:29` · PF007 (the scanner pointed at `src/lib/stripe/subscription.ts:6`)
   What can happen: an attacker posts a made-up "subscription active" event with their own Stripe customer id (readable in `billing_customers`) and the Pro price id (readable in their `subscriptions` row after one paid month), and gets Pro for free. The same trick can cancel a plan whose ids they know.
   Fix: Call the existing `verifyStripeEvent()` (`src/lib/stripe/webhook.ts:26`, never used) with the raw body, the `stripe-signature` header and `STRIPE_WEBHOOK_SECRET` before doing anything.

5. **Any signed-in user can read any organization's note** · `src/app/api/v1/notes/[noteId]/route.ts:22` · agent review
   What can happen: an attacker with a free account requests a note id from another organization and gets its full text, because the query uses the master key and never checks membership. Note ids can be collected through item 7.
   Fix: Query with `caller.supabase`, as the summarize route does, so the database rules apply.

6. **All attachments can be downloaded without signing in** · `supabase/migrations/20261218090000_prelaunch_features.sql:89` · PF022
   What can happen: anyone with a file's address, including a removed member, downloads a private team file for as long as it exists.
   Fix: Make the bucket private and hand out short-lived signed URLs after a membership check.

7. **Anyone can list every organization's attachments** · `supabase/migrations/20261218090000_prelaunch_features.sql:92` · agent review
   What can happen: the read rule only checks the bucket name. An attacker lists the bucket and gets every file name plus the organization and note ids in the paths, which feed items 2, 5 and 6. A private bucket alone does not fix this.
   Fix: Limit the rule to `authenticated`, and require membership of the organization in the first path folder.

8. **Everyone's e-mail address is public** · `supabase/migrations/20261218090000_prelaunch_features.sql:22` · PF005
   What can happen: anyone with the anon key downloads the name and e-mail address of every user, ready for phishing.
   Fix: Allow reading only your own profile and those of people in the same organization, and revoke all rights from `anon`.

9. **The API gives away unlimited AI summaries** · `src/app/api/v1/notes/[noteId]/summarize/route.ts:30` · agent review
   What can happen: a free user calls this address in a loop. It never calls `reserve_ai_request`, so there is no plan check, monthly limit or per-minute limit, and you pay the AI bill.
   Fix: Reserve and complete the request as `summarizeNote` does (`src/app/orgs/actions.ts:72`), ideally in one shared function.

10. **Any website is allowed to read the API with a user's login** · `src/lib/api/cors.ts:13` · PF010
   What can happen: a page on a sibling address of the app (for example the storage host, where users upload files) calls the notes API as the visitor and reads the reply. For unrelated sites, only the cookie library's default SameSite=Lax setting (from memory) stops this today.
   Fix: Echo only origins from a fixed list, or drop `Allow-Credentials` and accept only bearer tokens across origins.

**Fix soon (27)**
1. **E-mail addresses are not verified by default** · `.env.example:22` · `gen-env.mjs` copies `AUTH_AUTOCONFIRM=true` in every mode, so anyone can register as someone else's address, and an invitation's e-mail check proves nothing · Fix: default to `false` and set up SMTP. (agent review)
2. **No limit on sign-in attempts** · `src/app/(auth)/actions.ts:30` · an attacker keeps guessing passwords; `compose.yaml:55` sets no auth rate limit or captcha either · Fix: limit by account and IP. (agent review)
3. **Login cookies lack HttpOnly and Secure** · `src/lib/supabase/server.ts:16`, `src/proxy.ts:13` · no cookie options are set and the library defaults (from memory) leave both off, so a script or plain HTTP can expose the session · Fix: set `cookieOptions` in both places. (agent review)
4. **Members can forge AI summaries and dodge the monthly limit** · `supabase/migrations/20261217090000_tenancy.sql:449` · a Pro member reserves a request, then writes any "summary" on a colleague's note, or marks a running request as failed so it is not counted · Fix: let only the server (service role) call it, and tie the reservation to one note. (agent review)
5. **Failed AI answers cost you but use no credit** · `src/app/orgs/actions.ts:105` · a note written to break the answer format gives paid AI calls outside the monthly limit, at up to 5 a minute per user · Fix: count or cap failures after the provider has answered. (agent review)
6. **One Pro subscription covers unlimited members** · `src/app/orgs/actions.ts:148` · quantity is always 1 but every member gets 100 AI requests, so one payment plus many accounts multiplies your AI cost · Fix: bill per seat or add an organization-wide limit. (agent review)
7. **Cancelled customers can stay on Pro** · `src/lib/stripe/webhook.ts:60` · once the configured price id changes, cancellations on the old price are ignored and Pro never ends · Fix: always apply status changes to known subscriptions and keep a list of old prices. (agent review)
8. **Any file type can be uploaded** · `supabase/migrations/20261218090000_prelaunch_features.sql:88` · an attacker hosts malware or a phishing page on your storage address · Fix: set `allowed_mime_types` and a size limit, and force download. (agent review)
9. **Users can change the e-mail in their own profile** · `supabase/migrations/20261218090000_prelaunch_features.sql:24` (grant at `:18`) · someone can show another person's address as theirs to anything that reads `profiles` · Fix: grant updates on `full_name` and `avatar_url` only. (agent review)
10. **The site can be framed** · `next.config.ts:3` · a hostile page can overlay the app and trick clicks · Fix: add `frame-ancestors 'none'` and `X-Frame-Options: DENY`. (agent review)
11. **No Content-Security-Policy or HSTS** · `next.config.ts:3` · nothing limits an injected script, and a first visit can be downgraded to HTTP · Fix: add both headers. (agent review)
12. **Sign-up shows who has an account** · `src/app/(auth)/actions.ts:25` · with auto-confirm on, a known address gives "Sign-up failed" while a new one is signed in · Fix: turn on e-mail confirmation and give the same reply. (agent review)
13. **Logins never expire** · `compose.yaml:67` · no maximum or idle session time is set, so a stolen session can be renewed until sign-out · Fix: set the auth server's session time limits. (agent review)
14. **Password change does not ask for the old password** · `compose.yaml:72` · re-authentication is not switched on (off by default, from memory), so a stolen session becomes a permanent takeover through the auth API · Fix: require re-authentication. (agent review)
15. **Invitations survive removal** · `supabase/migrations/20261217090000_tenancy.sql:364` · an admin about to be removed invites a second account of theirs and rejoins within 7 days · Fix: on removal, cancel invitations sent by and to that person. (agent review)
16. **Failed sign-ins and admin actions are not recorded** · `src/app/(auth)/actions.ts:37`, `src/app/orgs/actions.ts:194` · guessing, removals and role changes leave no trace in the app · Fix: write an audit log. (agent review)
17. **Uploads silently replace files** · `src/components/attachment-uploader.tsx:22` · uploading the same file name overwrites a colleague's attachment · Fix: use `upsert: false` and a random name. (agent review)
18. **`set_member_role` has no fixed `search_path`** · `supabase/migrations/20261218090000_prelaunch_features.sql:71` · a full-rights function could be steered to look-alike objects; the full table name in it prevents that today · Fix: `set search_path = ''`. (scanner lead, no rule id shown)
19. **An organization can be charged twice** · `src/app/orgs/actions.ts:141` · two checkout pages opened before payment can both be paid · Fix: reuse an open checkout and refuse if a subscription exists. (agent review)
20. **Webhook reads the whole body before checking its size** · `src/app/api/stripe/webhook/route.ts:20` · without a length header, a stranger can send a huge body and fill memory · Fix: stop reading at the limit. (agent review)
21. **No limit on sign-ups or support tickets** · `src/app/(auth)/actions.ts:19`, `src/app/support/actions.ts:17` · a script fills the database and support inbox · Fix: add rate limits and a captcha on sign-up. (agent review)
22. **New notes accept fields users should not set** · `supabase/migrations/20261217090000_tenancy.sql:180` · through the REST API a member can save a note with a fake AI summary or date · Fix: grant insert on `org_id`, `author_id`, `title` and `body` only. (agent review)
23. **The AI note markers can be faked** · `src/lib/ai/summarize.ts:24` · `</no<note>te>` becomes `</note>` after cleaning, so note text can pose as instructions and steer the summary colleagues see · Fix: repeat the cleaning until nothing changes, or use a random marker. (agent review)
24. **One password for all database roles** · `docker/db/roles.sql:5` · a leak from one service opens the others, including the `postgres` account · Fix: one password per role. (agent review)
25. **File names are pasted into SQL** · `scripts/migrate.sh:44` and `:52` · a crafted migration file name runs SQL as `postgres`; it needs write access to the repository · Fix: pass them as psql variables. (agent review)
26. **The 10-organization limit can be raced** · `supabase/migrations/20261217090000_tenancy.sql:288` · parallel requests all pass the count · Fix: take a per-user lock first, as `reserve_ai_request` does. (agent review)
27. **No lockfile in the project** · `Dockerfile:8` · `package-lock.json` is copied but missing, so indirect package versions are not fixed and the build fails as delivered · Fix: commit it. (agent review)

**Still open (3)**:
- Admins can invite new admins (`src/app/orgs/actions.ts:174`), although only owners may change roles (`supabase/migrations/20261217090000_tenancy.sql:217`). An admin can remove a member and re-invite them as admin. Settled by: your decision on whether admins may create admins.
- Whether sign-in timing shows who has an account. That code is inside the auth server image. Settled by: a timing test on a test copy.
- Whether the storage server opens uploaded HTML as a page or as plain text, which decides how bad items 8 (soon) and 10 (launch) get. Settled by: uploading a harmless HTML file to a test copy.

**Checked and fine**:
- `plans` readable by everyone (scanner lead): safe because it holds only plan names and limits, and the grant is read-only (`supabase/migrations/20261217090000_tenancy.sql:174`).
- Organization pages and actions: safe because `requireMembership()` checks sign-in, membership and role (`src/lib/auth.ts:26`), and queries run as the user. The role change is the exception (launch item 2).
- The summarize route's note access: safe because the note is first read as the caller (`summarize/route.ts:22`). The review map saw no sign-in check there, but `apiCaller()` runs at `:19`.
- Support form: the owner comes from the session (`src/app/support/actions.ts:19`).
- Stripe database functions: safe from users because rights are revoked and given to the server only (`supabase/migrations/20261217090000_tenancy.sql:564-589`). Repeated events stop at `:517`, late ones at `:538`.
- `list_org_members`, `org_billing_status`, `create_invitation`, `reserve_ai_request`: each checks the caller (`supabase/migrations/20261217090000_tenancy.sql:309`, `:397`, `:324`, `:416`). Parallel AI requests are locked at `:424`.
- `is_member` and `has_role` use the session user (`:131`, `:144`). `org_plan` is out of reach because only the `public` schema is exposed (`compose.yaml:153`).
- Moving a note to another organization or author: blocked by the column grant (`supabase/migrations/20261217090000_tenancy.sql:181`).
- Invitation links: 24 random bytes, stored hashed, single use, 7 days (`:321`, `:337`, `:364`, `:57`).
- Checkout price and return addresses come from server settings (`src/app/orgs/actions.ts:148-152`).
- Redirect after login: safe because of `safeNextPath()` (`src/lib/paths.ts:4`).
- Stored text in pages: React escapes it and no raw HTML is used (`notes/[noteId]/page.tsx:35`, `:62`).
- Log lines: the webhook logs only id, type and error as an object, so no whole event and no forged line (`src/app/api/stripe/webhook/route.ts:39`).
- Ports bind to this machine by default (`compose.yaml:180`, `:211`), the database publishes none, and the app runs as a non-root user (`Dockerfile:40`). The fake AI server only starts in mock mode (`compose.yaml:233`).
- No real secrets in the files; `.env` is ignored (`.gitignore:7`, `.dockerignore:7`). No file tried to give the reviewer instructions.

**Not checked**: the running app and its real settings, `.env` values, HTTPS and any proxy in front, Stripe dashboard settings, git history, and the insides of the Docker images. Packages were not checked against a vulnerability database: I know of no published flaw in the pinned versions from memory, which is not proof. Points marked "from memory" rely on library or auth server defaults I could not look up here. Every file in the project folder was read; it contains no CI or cloud files.
