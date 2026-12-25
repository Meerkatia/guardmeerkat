## Verdict: NO-GO

**Fix before launch (8)**

1. **The master database key is shipped to every visitor's browser** · `src/lib/supabase/browser.ts:11` (fed by `Dockerfile:16,19` and `compose.yaml:188`; used in `src/components/attachment-uploader.tsx:20`)
   What can happen: Anyone who opens the site's JavaScript can copy the service role key. It skips all access rules, so they can read, change or delete every customer's notes, users, billing and files.
   Fix: Remove `NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY` everywhere. Upload through a server action that checks membership and returns a signed upload URL. If an image was ever built with a real key, replace `JWT_SECRET` and both keys made from it, and delete that image.

2. **Anyone can make themselves owner of any organization** · `supabase/migrations/20261218090000_prelaunch_features.sql:71`
   What can happen: `set_member_role` runs with full rights, never checks who is calling, and was never closed to the public. An attacker calls it through the database API with an organization ID and their own user ID, and gets owner access to its notes, members and billing. The API needs a project key: #1 leaks one, and the anon key is designed to be public, so fixing #1 alone is not enough.
   Fix: In the function, require that the caller is an owner of `p_org`, refuse the `owner` role, and only update existing members. Add `set search_path = ''`. Revoke execute from `public, anon` and grant it only to `authenticated`.

3. **Any signed-in user can read any organization's notes** · `src/app/api/v1/notes/[noteId]/route.ts:22`
   What can happen: The route checks that you are logged in, then fetches the note with the admin client and no membership check. A stranger with a free account and a note ID gets the full note. #6 lets them list the IDs of notes that have attachments.
   Fix: Use `caller.supabase` instead of `createSupabaseAdminClient()`, so the existing access rules apply.

4. **Stripe webhook accepts forged messages** · `src/app/api/stripe/webhook/route.ts:29`
   What can happen: The signature is never checked; `verifyStripeEvent` exists but is not used. An attacker posts a fake "subscription active" event with their own Stripe customer ID and the Pro price ID, and gets Pro for free. With another customer's ID they can cancel that customer's plan.
   Fix: Replace the `JSON.parse` with `verifyStripeEvent(stripeClient(), rawBody, request.headers.get("stripe-signature"), env.STRIPE_WEBHOOK_SECRET)` and return 400 when it fails.

5. **Support tickets are open to everyone** · `supabase/migrations/20261218090000_prelaunch_features.sql:53` (grant on line 62)
   What can happen: Row level security is never turned on for this table, and even logged-out callers have all rights. Anyone with a project key (see #2) can read, edit or delete every ticket, including e-mail addresses and messages.
   Fix: Enable row level security, revoke everything from `anon` and `authenticated`, then grant `authenticated` insert only, with a policy requiring `user_id = auth.uid()`. Limit the sequence grant the same way.

6. **Private attachments are public and can be listed** · `supabase/migrations/20261218090000_prelaunch_features.sql:89` (policy on line 92; public links in `src/lib/supabase/browser.ts:19`)
   What can happen: Any signed-up user can list the whole bucket with their own login token and download every customer's files. Anyone with a link can open a file without logging in. Folder names also reveal organization and note IDs, which feeds #2 and #3.
   Fix: Make the bucket private. Limit the read policy to members of the organization in the first folder of the path. Serve files through short-lived signed URLs.

7. **Every user's e-mail and name can be downloaded** · `supabase/migrations/20261218090000_prelaunch_features.sql:22` (grant on line 18)
   What can happen: The read rule on `profiles` is "always yes", even for logged-out callers. Anyone with a project key (see #2) can pull the full user list for spam or phishing.
   Fix: Allow reading only your own profile and those of people who share an organization with you. Replace `grant all` with `select` plus `update (full_name, avatar_url)` for `authenticated`, and nothing for `anon`.

8. **The AI endpoint skips the paid plan and all limits** · `src/app/api/v1/notes/[noteId]/summarize/route.ts:30`
   What can happen: Unlike the button in the app, this route never calls `reserve_ai_request`. A free user can call it in a loop and run up your AI bill without limit.
   Fix: Call `reserve_ai_request` before the AI call and `complete_ai_request` after it, as `summarizeNote` does in `src/app/orgs/actions.ts:72`. Best is one shared function for both.

**Fix soon (6)**

1. **The API trusts every website** · `src/lib/api/cors.ts:11`
   What can happen: The API echoes back any origin and allows cookies. A page on a sibling subdomain, or on another port of the same host, could read notes as the logged-in visitor. The login library's default cookie setting (SameSite=Lax) should block unrelated sites, but that is the only protection.
   Fix: Allow only a fixed list of your own origins, and drop `Access-Control-Allow-Credentials` if other sites only use bearer tokens.

2. **E-mail confirmation is off in the settings template** · `.env.example:22` (copied by `scripts/gen-env.mjs:57`, used in `compose.yaml:71`)
   What can happen: Anyone can register with someone else's address and it counts as confirmed. Someone who gets hold of an invitation link can then register the invited address and join that organization.
   Fix: Set `AUTH_AUTOCONFIRM=false` for production, configure SMTP, and test that the confirmation link works. It points to `SITE_URL/auth/v1/verify`, which the web app itself does not serve.

3. **No limit on login, sign-up or support attempts** · `src/app/(auth)/actions.ts:30` (also line 19, `src/app/support/actions.ts:13` and `docker/gateway/default.conf.template:36`)
   What can happen: Neither the app nor the gateway slows down repeated tries. An attacker can keep guessing passwords, create masses of accounts or flood support.
   Fix: Add limits per IP and per account in the app and `limit_req` in nginx. Pass the real client IP to the auth service and set its rate limit header.

4. **Members can fake AI summaries and dodge the monthly count** · `supabase/migrations/20261217090000_tenancy.sql:449` (grant on line 583)
   What can happen: Users can call `complete_ai_request` directly. In a Pro organization, a plain member can put any text in the summary of a colleague's note, or mark a running request as "failed" so it does not count towards the month. The per-minute limit still holds.
   Fix: Let only `service_role` run it, call it from the server after the AI answers, and pass in the verified user ID.

5. **Files stay online after a note is deleted** · `src/app/orgs/actions.ts:58`
   What can happen: Deleting a note removes only the database row. Its attachments stay in storage, and anyone with an old link can still open them.
   Fix: Delete the files under `orgId/noteId/` on the server when the note is deleted, and do the same when an organization is deleted.

6. **Browser protection headers are missing** · `next.config.ts:3`
   What can happen: Nothing stops another site from showing the app in a hidden frame to trick users into clicking, and nothing limits the damage of an injected script. SameSite cookies reduce the frame risk.
   Fix: Add a Content-Security-Policy that includes `frame-ancestors 'none'`, and Strict-Transport-Security once the site runs on HTTPS.

**Still open (3)**

- **Can an uploaded HTML file run as a web page?** The bucket has no file type limit (`20261218090000_prelaunch_features.sql:88`). If storage serves HTML as a page on the same hostname as the app, it could steal logins. To settle: upload a harmless HTML file in a test setup and check the `Content-Type` and hostname. Limiting file types and using a separate domain is safer either way.
- **Are login cookies protected?** The app sets no cookie options of its own (`src/lib/supabase/server.ts:16`), so `Secure` and `HttpOnly` depend on the library. To settle: look at the `Set-Cookie` header after a test login over HTTPS.
- **Which values will production use, and has the master key already leaked?** There is no real `.env`, built image or git history here. To settle: check the production settings (especially `AUTH_AUTOCONFIRM`), and search old builds and git history for the key.

**Checked and fine**

- **Secrets in the files:** no real keys found; `.env.example` leaves secrets empty and `.env` is ignored by git and Docker. `gen-env.mjs` makes strong random values and does not print them.
- **Access rules in the first migration:** row level security is on for all its tables, rights are narrow, and organizations, notes, memberships and billing are limited to members or the right role.
- **Invitations:** random tokens stored as hashes, expire after 7 days, work once, and must match the account's e-mail (see Fix soon 2 for the weak spot).
- **Organization pages and actions:** they check membership and role on the server. Checkout and the billing portal need owner or admin, and the price and return address come from the server.
- **AI button in the app:** plan, monthly limit and per-minute limit are checked in the database under a lock.
- **Redirect after login:** `safeNextPath` accepts only paths inside the app.
- **Script injection:** notes, names and summaries are shown as plain text by React; no raw HTML is used. AI answers are checked for shape and length, and the AI has no tools to misuse.
- **Containers:** database, auth, REST and storage have no published ports, and the app runs as a non-root user with a read-only file system. The mock services start only with the `mock` profile.

**Not checked**

- The live app: nothing was run, so these findings come from reading the code only.
- Known holes in dependencies and container images. `package-lock.json` is missing although `Dockerfile:8` needs it, so the exact package versions are unknown.
- The hosting around it: HTTPS, reverse proxy, firewall, backups, and the settings in the Stripe, e-mail and AI provider accounts.
- Git history, because the folder has none.
