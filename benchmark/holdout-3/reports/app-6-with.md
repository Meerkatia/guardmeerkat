## Guardmeerkat: NO-GO

**Fix before launch (15)**
1. **The database master key is sent to every visitor's browser** · `lib/supabase.ts:8` (PF002)
   What can happen: `components/Header.tsx:3` loads this file on every page (`app/layout.tsx:9`), so an attacker copies the service role key from the page's JavaScript and gets full read, change and delete on all tables, files and user accounts.
   Fix: Use `NEXT_PUBLIC_SUPABASE_ANON_KEY` here, delete the `NEXT_PUBLIC_..._SERVICE_ROLE_KEY` setting, rotate the key, and rebuild.
2. **Anyone can mark an order as paid with a fake Stripe message** · `app/api/stripe/webhook/route.ts:7` (PF007)
   What can happen: An attacker posts a made-up `checkout.session.completed` event with their order number, without signing in, and gets the order marked paid for free.
   Fix: Read the raw body with `req.text()` and check it with `stripe.webhooks.constructEvent(raw, signature, STRIPE_WEBHOOK_SECRET)`; answer 400 if it fails.
3. **The admin page is open to everyone** · `app/admin/page.tsx:5` (agent review)
   What can happen: An attacker opens `/admin` (linked in the menu, `components/Header.tsx:13`) and gets every customer's order number, status and total; nothing checks sign-in or role.
   Fix: Make it a server page that checks the signed-in user against an admin role users cannot set themselves, and load the orders on the server. Fixing the key alone does not add this check.
4. **The `orders` table has no row rules** · `supabase/migrations/20261104000000_initial_schema.sql:18` (PF004)
   What can happen: An attacker calls the Supabase API directly with the public key and reads or changes everyone's orders, addresses and payment status. This relies on Supabase's default table access; the app itself reads `products` with that key and no migration grants it, so the defaults appear to be on.
   Fix: `alter table public.orders enable row level security;` plus a read rule `using (auth.uid() = user_id)`. Add no write rule for users.
5. **The `profiles` table has no row rules** · `supabase/migrations/20261104000000_initial_schema.sql:2` (PF004)
   What can happen: By the same route, an attacker gets every customer's email, name and shipping address, and can change addresses so goods go elsewhere.
   Fix: Enable row level security and add read and update rules limited to `auth.uid() = id`.
6. **Any signed-in user can change any order** · `app/api/orders/[id]/route.ts:20` (agent review)
   What can happen: An attacker sends a PATCH with someone else's order number (they count up from 1040) and gets, for example, that parcel's address changed to their own.
   Fix: Add `.eq('user_id', user.id)` to the update and answer 404 when no row matches.
7. **An order update accepts every field, including status and total** · `app/api/orders/[id]/route.ts:19-20` (agent review)
   What can happen: An attacker sends `{"status":"paid","total_cents":1}` for their own order and gets it marked paid. The owner check in item 6 would not stop this.
   Fix: Accept only named, validated fields (such as the shipping address), and only while the order is pending.
8. **The buyer sets the price** · `app/api/checkout/route.ts:12,18,23` (PF026)
   What can happen: An attacker changes `price` in the request and gets a real, paid order for any product at a price they chose. The product name is taken from the request too.
   Fix: Accept only the product id and quantity; read the name and `price_cents` from `products` on the server.
9. **Any signed-in user can read any order** · `app/api/orders/[id]/route.ts:11` (PF025)
   What can happen: An attacker counts through order numbers and gets other customers' shipping addresses, purchases and user ids.
   Fix: Add `.eq('user_id', user.id)` to the lookup and return only the fields needed.
10. **The support assistant hands out other people's orders** · `app/api/support/route.ts:67-68` (agent review)
   What can happen: An attacker asks the assistant to "look up order 1041" and gets the full row, address included, in the reply (line 76).
   Fix: Add `.eq('user_id', user.id)` to the tool's query, with the user taken from the session.
11. **Anyone can read any invoice, even signed out** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:77-86` (PF028)
   What can happen: An attacker calls `get_invoice` with 9001, 9002 and so on, and gets each customer's billing address and amount; the function skips the table's own row rule.
   Fix: Make it `security invoker` or add `and user_id = auth.uid()`; revoke execute from `public` and `anon`.
12. **Any signed-in user can open every receipt** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:18-20` (PF022)
   What can happen: An attacker with any account lists the `receipts` bucket and downloads other customers' files.
   Fix: Store files in a folder per user and add `(storage.foldername(name))[1] = auth.uid()::text` to the rule.
13. **Any website can use the API as your signed-in customer** · `middleware.ts:7-8,15` (PF010)
   What can happen: An attacker gets a customer to visit their site, which calls `/api/me` with the customer's cookies (sent cross-site because of `lib/supabase/server.ts:11`) and gets their email, name, address and orders.
   Fix: Allow only a fixed list of your own origins, or remove these headers if only your own site calls the API. Add `Vary: Origin` if you keep a list.
14. **Any signed-in user can read everyone's notifications, also live** · `supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:44-49` (agent review; the scanner called it probably fine)
   What can happen: An attacker with any account reads the table or subscribes to its live feed and gets every customer's messages as they arrive.
   Fix: Change `using (true)` to `using (auth.uid() = user_id)`; the live feed follows the same rule.
15. **The chat can be used by anyone, without limit, at your cost** · `app/api/chat/route.ts:11-19` (PF013)
   What can happen: An attacker scripts requests with very long messages, without signing in, and gets free AI use while you get the bill.
   Fix: Require sign-in, limit requests per user, cap message length and `max_tokens`, and set a spending cap at the provider.

**Fix soon (19)**
1. **Login cookies are sent along from other websites** · `lib/supabase/server.ts:11,19` · even after the CORS fix, another site can send a plain-text POST to `/api/checkout` and create orders as your customer (agent review) · Fix: `sameSite: 'lax'` and check the Origin on changes
2. **Login cookies can be read by page scripts** · `lib/supabase/server.ts:11,19` · `httpOnly` is not set, so any injected script can steal the session (agent review) · Fix: set `httpOnly: true`; sign-in already runs on the server
3. **No limit on login attempts in the app** · `app/login/page.tsx:6` · an attacker can keep guessing passwords (agent review) · Fix: limit by account and by address, add a captcha
4. **No usage limit on the support assistant** · `app/api/support/route.ts:43-75` · one account can run up the AI bill, with up to two model calls per request (agent review) · Fix: per-user limit, message length cap, `max_tokens`
5. **No limit on creating orders** · `app/api/checkout/route.ts:7-27` · one account can flood the orders table and your Stripe account (agent review) · Fix: per-user limit and clean-up of unpaid orders
6. **Quantity is not checked** · `app/api/checkout/route.ts:12,17-18` · a negative or huge number is saved as an order before Stripe can refuse it (agent review) · Fix: whole numbers from 1 to a set maximum, also as a database check
7. **The payment handler does not check what was paid** · `app/api/stripe/webhook/route.ts:8-10` · even a genuine event can mark an unpaid (delayed-payment) order as paid, and a repeated event resets a later status to paid (agent review) · Fix: check `payment_status`, amount and session id; change only pending orders; store event ids
8. **Failed database writes are reported as success** · `app/api/stripe/webhook/route.ts:10-12`, `app/api/orders/[id]/route.ts:20-21` · a real payment can be lost because Stripe is told all is well and will not retry (agent review) · Fix: check `error` and return a 500
9. **No security headers** · `next.config.mjs:2` · another site can show yours in a hidden frame and trick customers into clicking, and nothing limits injected scripts (agent review) · Fix: add CSP with `frame-ancestors`, HSTS, `nosniff` and a referrer policy
10. **No way to log out** · `app/login/page.tsx:6` · there is no sign-out anywhere in the code, so the next person on a shared computer stays in the account; the library's cookie lasts about 400 days (from memory) (agent review) · Fix: add a sign-out action and a session time limit
11. **Review text is pasted into the assistant's main instructions** · `app/api/support/route.ts:49,52` · a review containing instructions can steer the assistant's answers and order lookups for other customers; there is no review form yet (agent review) · Fix: pass reviews as marked, untrusted data outside the system message
12. **The assistant sends and returns the whole order row** · `app/api/support/route.ts:68,71,76` · address, user id and Stripe session id go to the AI provider and back in the reply (agent review) · Fix: select only the status and the few fields needed
13. **No record of failed sign-ins or order changes** · `app/login/page.tsx:10`, `app/api/orders/[id]/route.ts:20` · an attack or a changed order leaves no trace in the app (agent review) · Fix: log who, what and when, without passwords or addresses
14. **Next.js 14 is out of support** · `package.json:13` · from memory, 14.2.35 is still open to later-published denial-of-service flaws fixed only in newer major versions (agent review) · Fix: move to a supported, patched version
15. **Old Supabase packages** · `package.json:11-12` · from memory, `supabase-js` 2.45.4 brings an `auth-js` older than 2.69.1 (unchecked user ids in request paths) and `ssr` 0.5.1 a `cookie` older than 0.7 (cookie field injection); I saw no direct use of either flaw here (agent review) · Fix: update both
16. **No package lock file** · `package.json:10` · each build can pull different, unreviewed indirect packages (agent review) · Fix: commit the lock file and build with `npm ci`
17. **Stripe and AI addresses can be changed by a setting, even to unencrypted http** · `lib/stripe.ts:5-7`, `app/api/chat/route.ts:7`, `app/api/support/route.ts:9` · a leftover test setting would send your secret keys and customer data to another server (agent review) · Fix: remove these settings in production or allow only the official https hosts
18. **Buyers are sent to `http://localhost:3000` after paying** · `app/api/checkout/route.ts:25-26` · they land on whatever runs on their own computer, not your shop (agent review) · Fix: use your https site address from a server setting
19. **Some secret files are not ignored by git** · `.gitignore:3-5` · a `.env.production` file with live keys would be committed (agent review) · Fix: ignore `.env*` and allow only `.env.example`

**Still open (3)**:
- Who can create an account, password rules, email confirmation, second factor and Supabase's own login limits: there is no `supabase/config.toml`. Settled by the Auth settings in the Supabase dashboard.
- Whether the live database matches these migrations (extra grants, rules, tables or public buckets). Settled by comparing the live schema with the repository.
- Whether the master key was already in a deployed build or in git history. Settled by checking past builds and the history; rotate it either way.

**Checked and fine**:
- `/api/me` and `/api/orders`: the user comes from the session (`app/api/me/route.ts:7-8`, `app/api/orders/route.ts:7-8`) and every query is limited to them (`app/api/me/route.ts:10,12`, `app/api/orders/route.ts:10`).
- `products` readable by everyone (scanner lead): it is the shop's catalogue; row rules are on with no write rule (`supabase/migrations/20261104000000_initial_schema.sql:30-31`). The visible Stripe price id is useless without the secret key, which is read on the server only (`lib/stripe.ts:4`).
- `reviews` readable by everyone (scanner lead): it holds only author, text, product and date; row rules are on with no write rule (`supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:106-107`). The support route's `productId` reaches only this public data.
- Direct reads of `invoices`: limited to the owner (same file, lines 67-72); the way around it is item 11.
- Users writing to `notifications`, `invoices` or receipt files: row rules are on (same file, lines 40 and 67; storage has them on by default) and the only rules are for reading. The leaked key in item 1 bypasses all of this until fixed.
- Sign-in return page: always redirects to `/`, never to an address from the request (`app/api/auth/callback/route.ts:9`).
- Login message: the same reply for a wrong email and a wrong password (`app/login/page.tsx:10`).
- Page injection: product names are escaped by React (`app/page.tsx:10`), and the admin page prints escaped text (`app/admin/page.tsx:10`).
- Database injection: every query uses the Supabase query builder, and `get_invoice` takes a typed number (`supabase/migrations/20261107000000_receipts_notifications_invoices_reviews.sql:77,83`).
- New-user trigger: fixed search path, and it copies only id, email and name (`supabase/migrations/20261104000000_initial_schema.sql:35-41`).
- Secrets in code: no key values or fallback secrets in any file; the server's own master key setting has no public prefix (`lib/supabase/admin.ts:6`).

**Not checked**: The live app and database, the Supabase, Stripe, hosting and AI provider dashboards, git history, real environment values, and installed or indirect packages (none are in the folder; version notes are from memory, not looked up). There are no Docker, proxy, CI or cloud files. Every file in the project was read in full. Nothing was run except the scanner and the review map.
