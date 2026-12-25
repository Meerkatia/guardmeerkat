## Verdict: NO-GO

**Fix before launch (8)**
1. **Anyone can sign in as anyone, including admin, with no password** · `src/app/api/login/route.ts:9`
   What can happen: An attacker sends just `{"user":"admin"}` or a customer's username and gets a valid 8-hour session cookie for that account. The home page even offers a button for each account (`src/components/SignIn.tsx:6`).
   Fix: Require real proof of identity (a hashed password, an email link or a sign-in provider) before setting the cookie. Remove the account buttons, limit repeated attempts, and give the same error for an unknown user and a wrong password.

2. **Customer export is open to the whole internet** · `src/app/api/admin/export/route.ts:5`
   What can happen: Anyone who opens `/api/admin/export`, without signing in, downloads every customer's username, name, email, home address and order count. Only the link is hidden from non-admins, not the data.
   Fix: At the top of the handler call `getRequestUser(req)`. Return 401 if there is no user and 403 if `user.role !== "admin"`.

3. **Debug page gives away the payments key** · `src/app/api/debug/route.ts:13`
   What can happen: Anyone who opens `/api/debug`, without signing in, gets the full payments key, including the real one set on the server. They could then use your payments account with whatever rights that key has.
   Fix: Delete this route. If it has ever been reachable online, replace the key with the payment provider.

4. **Payments key is written in the code** · `src/lib/config.ts:5`
   What can happen: Anyone who can see the code (staff, contractors, a leaked copy or repo) can copy the key (`elfpay...`), and the app quietly uses it if the server setting is missing.
   Fix: Cancel this key and issue a new one. Keep it only in `ELF_PAYMENTS_KEY`, remove the fallback, and make the app refuse to start without it. Clean it from git history too.

5. **Session signing secret is written in the code** · `src/lib/config.ts:6`
   What can happen: If `SESSION_SECRET` is not set on the server, anyone who knows the fallback (`elf-or...`) can make a valid cookie for any user, including admin. This still works after login is fixed.
   Fix: Remove the fallback and refuse to start without `SESSION_SECRET`. Set a new long random value, which also signs everyone out.

6. **Any signed-in user can read anyone's order through the API** · `src/app/api/orders/[id]/route.ts:12`
   What can happen: Bob calls `/api/orders/1001` and gets Alice's name, email, home address and items. Order numbers run in sequence, so a simple loop collects them all.
   Fix: Also require `order.owner === user.username` (or an admin role), and return the same 404 when it does not match.

7. **The order web page has the same hole** · `src/lib/orders.ts:25`
   What can happen: Bob opens `/orders/1001` and sees Alice's order and address. `getOrderForUser` checks that someone is signed in but never checks who owns the order. Fixing only the API leaves this open.
   Fix: Use `orders.find((o) => o.id === id && o.owner === user.username)`, with an explicit admin exception if you want one. Use this one function in the API route too.

8. **Buyers can set their own price** · `src/app/api/checkout/route.ts:21`
   What can happen: A signed-in buyer sends `{"itemId":2,"price":1}` and the $49 sled is ordered for 1 cent. Zero and negative prices are accepted too.
   Fix: Always use `item.price` from the server's catalog and ignore `body.price`. Stop sending `price` from `src/components/BuyButton.tsx:15`.

**Fix soon (2)**
1. **A stolen session cookie works forever** · `src/lib/session.ts:12`
   What can happen: The signed value is only the username, so it never changes. Someone who copies a cookie once keeps access after the 8 hours and after the user signs out, because both only clear the cookie in that user's browser.
   Fix: Put a random session ID and an expiry in the signed value, and check both on the server. Delete the session on the server at sign-out.

2. **No limit on order size or number of orders** · `src/app/api/checkout/route.ts:19`
   What can happen: A signed-in user can order an absurd quantity, or script endless orders. Each one is kept in server memory (line 30), so this can fill the system with junk and eventually slow or crash it.
   Fix: Accept only whole numbers from 1 to a sensible maximum (such as 20), reject everything else, and limit orders per user per minute.

**Still open (4)**:
- Does the payments key in the code work? Its text is marked as live, but I did not try it. The payment provider's dashboard would settle it, along with any use you don't recognise. Treat it as leaked until then.
- Is `SESSION_SECRET` set on the live server? The hosting settings would show it. If not, item 5 can be used right now.
- Is the session cookie always marked HTTPS-only? `src/app/api/login/route.ts:20` decides from the request address, which can look like plain HTTP behind some hosting proxies. Look for `Secure` on the live login response, or always set it in production.
- Is payment taken anywhere? Checkout records an order without charging, and nothing here uses the payments key except the debug page. Ask whoever handles payment, and don't ship orders until payment is confirmed on the server.

**Checked and fine**:
- Order list (`/api/orders` and the home page): shows only the signed-in user's own orders.
- Cookie signature check: uses HMAC-SHA256 and a safe comparison, so a cookie can't be forged without the secret.
- Cookie settings: page scripts can't read it (`httpOnly`), and `sameSite: lax` stops other sites from placing orders as your user.
- Catalog API: returns only item IDs, names and prices.
- Script injection: pages show all data as plain text through React, with no raw HTML.
- Database, command and outgoing-request attacks: the server code has no database queries, shell commands, file access or outgoing requests.
- Secrets in the browser: no browser component imports the config file. The key leaks through the debug page, not the page code.
- `.gitignore`: covers `.env` files, and there are none in the folder.
- Sample customers and orders: they use made-up names and `example.test` emails.

**Not checked**:
- The live app: nothing was run, so all findings come from reading the code.
- Dependencies: versions were not compared with known security problems, and there is no lockfile, so the exact installed versions are unknown. Commit one and run `npm audit`.
- Git history: there is no git folder here, so older leaked secrets would not show.
- Hosting: server settings, HTTPS, firewall, logs, backups and security headers added there. The app sets no security headers itself (`next.config.ts:3`).
- The payment provider account.
