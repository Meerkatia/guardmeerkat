## Verdict: NO-GO

**Fix before launch (12)**

1. **The database master key is sent to every visitor's browser** · `lib/supabase.ts:8`
   What can happen: The browser client uses `NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY`. `NEXT_PUBLIC_` values are built into the page scripts, and the shared header (`components/Header.tsx:3`) loads this client on every page. Anyone can copy the key, skip all access rules, and read, change or delete every table, file and user account.
   Fix: Use `NEXT_PUBLIC_SUPABASE_ANON_KEY` here and delete the public service-role variable everywhere, including hosting settings. If this was ever built, deployed or shared with a real key, replace that key in Supabase, then rebuild.

2. **Customer profiles and orders have no database access rules** · `supabase/migrations/20261104000000_initial_schema.sql:2` (profiles), `:18` (orders)
   What can happen: Row level security is never turned on for these tables. With Supabase's usual default grants, anyone with the public anon key can read all emails, names, addresses and orders, and change or delete them, without logging in.
   Fix: In a new migration, run `alter table ... enable row level security` on both tables. Add select policies: `auth.uid() = id` for profiles and `auth.uid() = user_id` for orders. Do not let customers write to orders directly.

3. **Anyone can mark an order as paid** · `app/api/stripe/webhook/route.ts:7`
   What can happen: The webhook trusts any request body. An attacker starts a checkout, gets their order number back, posts a fake `checkout.session.completed` event with it, and gets the goods without paying.
   Fix: Read the raw body with `await req.text()` and check it with `stripe.webhooks.constructEvent(body, signature, process.env.STRIPE_WEBHOOK_SECRET!)`. Reject failures with 400. Also check `payment_status === 'paid'` and that the session id and amount match the order.

4. **The buyer chooses the price** · `app/api/checkout/route.ts:12` (used at `:18` and `:23`)
   What can happen: A logged-in user sends `price: 50` for a $49 shoe and really pays 50 cents. Stripe confirms it as a normal payment.
   Fix: Accept only `productId` and `quantity`. Look up the name and `price_cents` (or `stripe_price_id`) in the database, and require a whole quantity from 1 to a sensible maximum.

5. **Any logged-in user can change any order** · `app/api/orders/[id]/route.ts:20`
   What can happen: The update uses the master key, does not check the owner, and accepts every field. An attacker can set their own order to `paid`, change its total, or redirect someone else's parcel to their own address.
   Fix: Add `.eq('user_id', user.id)`, allow only named fields such as `shipping_address`, and only while the order is unshipped. Never accept `status`, `total_cents` or `user_id`.

6. **Any logged-in user can read any order** · `app/api/orders/[id]/route.ts:11`
   What can happen: Order numbers count up from 1040. An attacker steps through them and collects every customer's address and purchases.
   Fix: Add `.eq('user_id', user.id)` to the query and return 404 when nothing matches.

7. **The support bot hands out other customers' orders** · `app/api/support/route.ts:68`
   What can happen: A logged-in user asks "look up order 1041". The lookup uses the master key with no owner check, and the full order, address included, comes back in the reply (`:76`).
   Fix: Add `.eq('user_id', user.id)` to the lookup in code; a prompt instruction is not enough. Select only the fields the bot needs and stop returning the raw `order`.

8. **Anyone can read any invoice, even without logging in** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:77` (open to everyone at `:86`)
   What can happen: `get_invoice` runs with owner rights, so it skips the correct invoice policy. An attacker calls it with 9001, 9002 and so on, and collects billing addresses and amounts.
   Fix: Make it `security invoker`, or add `and user_id = auth.uid()` to its query. Revoke execute from `public` and `anon`, and grant it only to `authenticated`.

9. **Any logged-in user can download everyone's receipts** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:18`
   What can happen: The policy checks only the bucket name. An attacker with any account can list the `receipts` bucket and download every file.
   Fix: Store files under the owner's user id and add `and (storage.foldername(name))[1] = auth.uid()::text` to the policy. Move any existing files to match.

10. **Any logged-in user can read everyone's notifications** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:44`
    What can happen: The policy is `using (true)`, and the table is on the live feed (`:49`). An attacker can read all past notifications and watch new ones for all customers as they arrive.
    Fix: Change the policy to `using (auth.uid() = user_id)`. The live feed follows the same rule.

11. **Other websites can act as your logged-in customers** · `middleware.ts:7`, `lib/supabase/server.ts:11` (and `:19`)
    What can happen: The API approves whatever site is asking, with credentials, and login cookies are set to `SameSite=None`. A customer who visits a malicious page can have their email, address and orders read through `/api/me`, and their orders changed. Browsers that block third-party cookies reduce this but do not remove it.
    Fix: Remove the cross-site headers, or allow only a fixed list of your own sites. Set the cookies to `sameSite: 'lax'` in both places. Check the `Origin` header on POST and PATCH.

12. **Anyone can run up your AI bill** · `app/api/chat/route.ts:11`
    What can happen: The chat needs no login and has no limit on requests, message size or reply length. A script can use it as a free AI service at your expense, or use up your quota.
    Fix: Require login or a bot check, add limits per user and per IP, cap message length and set `max_tokens`. Set a spending limit at the AI provider.

**Fix soon (4)**

1. **The support bot has no usage limits** · `app/api/support/route.ts:39`
   What can happen: Anyone with an account can send unlimited long messages. Each can trigger two paid AI calls.
   Fix: Add a per-user limit, cap message length and set `max_tokens`.

2. **Review text is treated as instructions to the support bot** · `app/api/support/route.ts:52`
   What can happen: Reviews go straight into the system prompt. A malicious review could make the bot mislead customers or trigger order lookups. The public cannot add reviews through this code once the master key is out of the browser, so the risk grows when you add a review form.
   Fix: Move reviews out of the system prompt, label them as untrusted text and limit their length. Keep the owner check from item 7 in code.

3. **The admin page has no login or admin check** · `app/admin/page.tsx:5`
   What can happen: Anyone can open `/admin`. Today it loads all orders using the exposed master key. Fixing the key and database rules stops the leak, but the page would then show only the visitor's own orders.
   Fix: Check for an admin role on the server before loading anything, and fetch the orders there. Keep the role somewhere users cannot edit, not in `user_metadata`.

4. **No protection against being framed by other sites** · `next.config.mjs:2`
   What can happen: Another site can show your pages inside its own and trick people into clicking or typing there. There is little to click today, so the impact is small.
   Fix: Add a `headers()` setting with `Content-Security-Policy: frame-ancestors 'none'` and `X-Content-Type-Options: nosniff`.

**Still open (4)**:
- **Whether the real master key has already leaked.** No env file is in the folder. Check whether hosting settings contain `NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY` and whether any build was published. If so, treat it as leaked.
- **Whether the live database matches these files.** Rules or grants may have been changed in the Supabase dashboard. Compare the live policies, table grants and bucket settings with the migrations.
- **Who can create an account.** There is no sign-up page, but Supabase may still allow sign-up directly. If it does, "any logged-in user" above means anyone. Check the Supabase Auth settings for sign-up, email confirmation and login attempt limits.
- **Whether secrets were ever committed.** The folder has no git history. Run a secret scan on the real repository.

**Checked and fine**:
- **Secrets in the code:** no hardcoded keys found. Stripe, OpenAI and the server-side Supabase key come from env variables, and `.gitignore` covers `.env` and `.env.local`.
- **`/api/me` and the `/api/orders` list:** both check the login and filter by the user's own id. The cross-site problem in item 11 still applies.
- **Product pages and routes:** they return only public product details. Products and reviews have access rules that allow public reading but no public writing.
- **Invoices table policy:** it correctly limits rows to their owner. Only the `get_invoice` function gets around it.
- **Login and its callback:** the callback always redirects to the home page, so it cannot send users to another site. Login errors do not reveal whether an email exists.
- **New-user database trigger:** it has a fixed search path and copies only the id, email and name.
- **Script or SQL injection:** none found. React escapes the displayed text, and database calls use the Supabase query builder.

**Not checked**:
- The live app, and the hosting, Supabase, Stripe and OpenAI settings. Nothing was run, so these findings come from reading the code.
- Known flaws in dependencies. There is no lockfile, and versions were not looked up; run `npm audit` before launch.
- How receipts, notifications, invoices and reviews are created. That code is not in this folder.
- Not a security issue, but it will break launch: checkout sends buyers back to `http://localhost:3000` (`app/api/checkout/route.ts:25-26`).
