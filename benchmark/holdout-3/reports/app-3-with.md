## Guardmeerkat: NO-GO

**Fix before launch (9)**
1. **Anyone can sign in as anyone, including the admin** · `src/app/api/login/route.ts:9` · agent review
   What can happen: an attacker posts `{"user":"admin"}` (or clicks "Sign in as admin", `src/components/SignIn.tsx:6`) and gets a valid admin session, because no password or other proof is asked for.
   Fix: use a real sign-in (an auth provider, or passwords hashed with argon2/bcrypt) plus a second factor for the admin. Remove the account picker.
2. **A public debug page hands out the payments key** · `src/app/api/debug/route.ts:13` · agent review
   What can happen: an attacker opens `/api/debug` without signing in and gets the full payments key, even if it is set properly in the environment, plus the Node version and environment name.
   Fix: delete the route and replace the payments key at the provider.
3. **The customer export is open to the internet** · `src/app/api/admin/export/route.ts:5` · agent review
   What can happen: an attacker opens `/api/admin/export` without signing in and gets every customer's name, email, home address and order count. Hiding the link from non-admins (`src/app/page.tsx:74`) does not protect the route.
   Fix: at the top of the route, call `getRequestUser(req)`; return 401 with no user and 403 unless `role === "admin"`.
4. **Sessions can be forged with a secret written in the code** · `src/lib/config.ts:6` · PF014
   What can happen: if `SESSION_SECRET` is not set, an attacker who has seen the code signs the name "admin" with the fallback (`elf-or...`) and gets an admin session.
   Fix: remove the fallback, stop the app from starting when the variable is missing, and set a long random value.
5. **Payments key written in the code** · `src/lib/config.ts:5` · PF001
   What can happen: an attacker who sees the repository or a copy of it reads the live-looking key (`elfpay...`) and gets whatever access to the payments account it allows.
   Fix: remove the fallback, fail when the variable is missing, and replace the key.
6. **The buyer sets the price** · `src/app/api/checkout/route.ts:21` · agent review
   What can happen: an attacker posts `{"itemId":2,"price":0}`, or a negative price, and gets a sled order recorded at that price.
   Fix: always use `item.price`; ignore `price` from the request and stop sending it in `src/components/BuyButton.tsx:15`.
7. **Orders are accepted without any payment** · `src/app/api/checkout/route.ts:30` · agent review
   What can happen: any signed-in attacker presses Buy and gets an order with status "processing" while nothing is charged. The payments key is used nowhere except the debug page.
   Fix: create the order as "awaiting payment" and move it to "processing" only after the provider confirms the server-calculated amount.
8. **Any customer can read other customers' orders through the API** · `src/app/api/orders/[id]/route.ts:12` · agent review (the scanner listed this as "probably fine"; it is a real hole)
   What can happen: an attacker signed in as bob requests `/api/orders/1001` and gets alice's name, email, address and items.
   Fix: return the order only if `order.owner === user.username` (or the user is an admin); otherwise 404.
9. **The order page has the same hole, in a different place** · `src/lib/orders.ts:25` · agent review
   What can happen: an attacker signed in as bob opens `/orders/1001` and gets alice's order and address, because `getOrderForUser` checks that there is a user but never compares the owner.
   Fix: add the owner (or admin) check inside `getOrderForUser` and make the API route use it too.

**Fix soon (15)**
1. **No limit on sign-in attempts** · `src/app/api/login/route.ts:7` · an attacker can try names, and later passwords, without end · Fix: limit by IP address and by account
2. **Test accounts and a known "admin" are built in** · `src/lib/data.ts:34` · an attacker already knows which accounts exist, including the admin · Fix: remove seeded users from the production build
3. **Session tokens never expire** · `src/lib/session.ts:8` · only the browser cookie has an 8-hour limit; the token holds just the name and a signature, so a stolen copy keeps working · Fix: put an expiry in the signed value and check it
4. **Signing out does not end the session** · `src/app/api/logout/route.ts:6` · a copied cookie still works after sign-out, and every sign-in gives the same token · Fix: random session ids stored on the server and deleted at sign-out
5. **Sign-in reveals who has an account** · `src/app/api/login/route.ts:11` · "unknown user" lets an attacker test names · Fix: one identical reply for every failure
6. **No ceiling on quantity** · `src/app/api/checkout/route.ts:19` · an attacker can order 1e300 of an item, or send 1e999 (infinity), and get a nonsense order and total · Fix: accept whole numbers from 1 to a sensible maximum
7. **Checkout can be repeated freely** · `src/app/api/checkout/route.ts:23` · a resent or doubled request creates another order each time · Fix: a one-time key per purchase
8. **No limit on creating orders** · `src/app/api/checkout/route.ts:30` · a script can add orders until the server runs out of memory · Fix: limit requests per user
9. **No limit on request size** · `src/app/api/login/route.ts:8`, `src/app/api/checkout/route.ts:14` · very large bodies are read whole into memory, at login without an account · Fix: reject bodies over a few KB
10. **Other sites can sign a visitor in or out** · `src/app/api/login/route.ts:8`, `src/app/api/logout/route.ts:4` · a hostile page can submit a form that switches the visitor to an account the attacker chose, so their orders land there · Fix: check the Origin header and require a JSON content type
11. **The cookie's Secure flag is conditional** · `src/app/api/login/route.ts:20` · if the app sees plain http, the session cookie can travel unencrypted and be stolen · Fix: always `secure: true` in production
12. **No security headers** · `next.config.ts:3` · another site can frame the shop and trick clicks on Buy where the cookie is sent (such as a sibling subdomain), and nothing limits injected scripts or forces HTTPS · Fix: add CSP with `frame-ancestors`, HSTS, nosniff and Referrer-Policy
13. **Nothing is recorded** · `src/app/api/login/route.ts:10`, `src/app/api/admin/export/route.ts:5` · failed sign-ins and customer exports leave no trace, so an attack goes unseen · Fix: log who, what and when, without secrets
14. **Orders live only in memory, with counted ids** · `src/lib/data.ts:70`, `src/app/api/checkout/route.ts:6` · ids are easy to guess; a restart loses new orders and gives 3001 to someone else · Fix: a database with random order ids
15. **No lockfile** · `package.json:11` · indirect packages can change between builds, so a bad release can slip in unnoticed · Fix: commit the lockfile and build with `npm ci`

**Still open (1)**: whether the `elfpay...` key is real and has already been used by someone else. The payments provider's key list and usage log would settle it; treat it as leaked until then.

**Checked and fine**:
- Order list: safe because `src/app/api/orders/route.ts:6-9` requires sign-in and `src/lib/orders.ts:19` returns only the user's own orders. The home page uses the same filter (`src/app/page.tsx:10`).
- Checkout, a "no sign-in check seen" lead on the map: it does check, at `src/app/api/checkout/route.ts:10-13`, and the owner comes from the session (line 25). The single-order route also requires sign-in (`src/app/api/orders/[id]/route.ts:8-11`); its problem is ownership.
- Catalog without sign-in: it returns only the product list the home page shows everyone (`src/app/api/catalog/route.ts:5`).
- Logout without sign-in: it only clears the caller's own cookie (`src/app/api/logout/route.ts:6`).
- Session signature: HMAC-SHA256 with a constant-time comparison (`src/lib/session.ts:8`, `:22`), sound once the secret is.
- Cookie: scripts cannot read it (`src/app/api/login/route.ts:18`), and SameSite=Lax (`:19`) stops forged checkouts from unrelated sites.
- Negative or zero quantity: raised to at least 1 (`src/app/api/checkout/route.ts:19`).
- Script injection: order values are shown as React text, which is escaped (`src/app/orders/[id]/page.tsx:34-68`); there is no raw HTML.
- Secrets in browser code: the two client components (`src/components/BuyButton.tsx`, `src/components/SignIn.tsx`) do not import the config.
- `.env*` and `*.pem` files are kept out of git (`.gitignore:27`, `:20`).
- Not present in this project: database, SQL, shell commands, uploads, redirects, server-side fetches, webhooks, AI tools, CORS rules. No text in the files tried to instruct the reviewer.

**Not checked**: the live app and its hosting, proxy, HTTPS and environment settings (the project has no Docker, proxy, CI or cloud files); git history (none in the folder); published flaws in packages. From memory I know of none for next 16.5.1 or react 19.3.1, but I looked nothing up, and without a lockfile the indirect packages are unknown. All project files were read; nothing was run or attacked.
