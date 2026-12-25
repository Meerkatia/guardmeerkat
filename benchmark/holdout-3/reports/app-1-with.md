## Guardmeerkat: NO-GO

**Fix before launch (19)**

1. **A public debug page hands out the login secrets** · `routes/debugRoutes.js:18` (session secret at `:20`, mounted at `app.js:146`) · agent review
   What can happen: anyone opens `/debug/config` without signing in, reads the key that signs logins, and makes their own admin token.
   Fix: delete the debug routes, then replace both secrets because they must be treated as leaked.

2. **Any user can make themselves admin by saving their profile** · `routes/userRoutes.js:30`, `models/User.js:74` · agent review
   What can happen: a customer adds `role=Admin` to the profile form, signs in again at the admin portal and gets the admin panel. The same hole lets them take another person's email or set `profile_picture` to someone else's upload and delete that file (`controllers/userController.js:52`).
   Fix: save only `full_name` and `bio`; ignore every other field.

3. **The app runs with login secrets written in the code** · `config/security.js:11`, `.env.example:11`, `package.json:11` · agent review
   What can happen: if `NODE_ENV` is not `production`, or `.env.example` is copied, the signing key is the known `develo...`. An attacker signs an admin token with it. Seeded ids such as `admin-demo` are easy to guess.
   Fix: remove the fallback, refuse to start without long random secrets, and reject the example values.

4. **The seeded admin has a published password** · `seed.js:98`, `.env.example:14` · agent review
   What can happen: after seeding with the example file, an attacker signs in as `admin@shopnexus.cyou` with `ShopNe...`. All seeded vendor accounts share it too.
   Fix: never seed demo accounts in production; remove the password from the example and create the admin with a unique one.

5. **A seller can run code in the admin's browser** · `views/admin/dashboard.ejs:1`, `controllers/productController.js:12` · agent review
   What can happen: a seller puts `</script><script>...` in a product category (or a top-selling product's name) and buys the item once with cash on delivery. When an admin opens the dashboard, the script acts as the admin.
   Fix: escape `<` as `\u003c` in every JSON block placed in a page (also `views/admin/finance.ejs:67-87`), and accept only known categories.

6. **Other websites can act as a signed-in user, including the admin** · `services/authSession.js:33`, `app.js:54` · agent review
   What can happen: an admin visits an attacker's page, which silently posts to `/admin/users` and creates an admin account for the attacker. The login cookie is `SameSite=None` and no form has a CSRF token.
   Fix: set the cookie to `Lax` or `Strict` and add a CSRF token to every form that changes something.

7. **Order search shows every customer's orders** · `controllers/orderController.js:671` · agent review
   What can happen: a customer sends `{"filter":{"user_id":{"$ne":"x"}}}` to `/orders/search` and gets everyone's orders with addresses and phone numbers.
   Fix: accept only a plain search text and status, and set `user_id` last.

8. **Pay for a cheap cart, receive an expensive one** · `controllers/orderController.js:615` · agent review
   What can happen: a customer starts a small order that needs an OTP, adds expensive items, then confirms. The order takes the new items but keeps the old price.
   Fix: store the items and prices with the pending order and use those when confirming.

9. **The payment OTP is always the same code** · `controllers/orderController.js:610` · agent review
   What can happen: anyone who learns the fixed four-digit code in the source confirms any payment without the cardholder. Wrong guesses are also unlimited.
   Fix: let the bank or payment provider do this step; otherwise use a random, short-lived, single-use code with a few attempts.

10. **Google Pay and Apple Pay orders are free** · `controllers/orderController.js:75` · agent review
    What can happen: a customer posts `payment_method=GOOGLE_PAY` with no payment token and gets a paid order.
    Fix: turn both off until the server verifies a real payment with the provider.

11. **Card payments and wallet top-ups never charge a card** · `services/cardSimulator.js:39`, `controllers/walletController.js:113` · agent review
    What can happen: a customer types any number that passes the checksum, tops up to 10,000 at a time, and orders real goods.
    Fix: connect a real payment provider and credit money only after its confirmed server-side result.

12. **A seller coupon can create wallet money** · `services/pricingService.js:42`, `controllers/vendorController.js:331`, `controllers/orderController.js:523` · agent review
    What can happen: a seller creates a `first_order` coupon worth 10,000%, then uses it from a new customer account and pays by wallet. The total is negative, so the wallet goes up.
    Fix: check type and value on the server (1–100%, sensible fixed amounts), cap every discount at the subtotal, and refuse negative totals.

13. **One gift card can be redeemed several times** · `controllers/walletController.js:60-69` · agent review
    What can happen: two accounts send the same code at once. Both pass the check during the 800 ms wait, and both are credited.
    Fix: mark the card used in one conditional update (`is_active: true` in the query) and credit only if that update changed a row.

14. **The same wallet balance can be spent twice** · `controllers/orderController.js:198` and `:523`, `models/Wallet.js:43` · agent review
    What can happen: a customer sends two wallet orders at once from two sessions. Both see the full balance, and both write the same reduced balance.
    Fix: subtract in one conditional update (`balance >= amount`) before creating the order.

15. **Cancelling twice at once can refund twice** · `controllers/orderController.js:778-829` · agent review
    What can happen: a customer sends overlapping cancel requests. The status changes only at the end, so a second request can add the refund and the stock again.
    Fix: change the status to cancelled first, in one conditional update, and refund only if that succeeded.

16. **The same refund can be paid more than once** · `controllers/adminController.js:788` · agent review
    What can happen: a customer files several requests for one order (nothing stops it at `orderController.js:749`). Each one an admin approves pays the full amount again; repeating an approval also pays again.
    Fix: approve only a `PENDING` refund, once per order, in one conditional update, and cap the total at what was paid.

17. **Cash-on-delivery orders pay cashback before any money arrives** · `controllers/orderController.js:548` · agent review
    What can happen: a customer places a large cash order, spends the instant cashback, then cancels. Their wallet goes below zero and they leave the account.
    Fix: grant cashback only after delivery and confirmed payment.

18. **Any signed-in user can delete any review** · `controllers/reviewController.js:54` · PF029
    What can happen: a seller reads review ids from the public `/reviews/:productId` and deletes every bad review.
    Fix: allow only the author or an admin, as `updateReview` already does at `:72`.

19. **A seller can answer questions on another shop's product** · `controllers/vendorController.js:452` · agent review
    What can happen: a rival asks a question from a customer account, reads its id at `/questions/mine`, and answers it as "Vendor". The false answer appears on the other shop's product page.
    Fix: require `question.vendor_id === req.user.id`.

**Fix soon (41)**

1. **No limit on login attempts** · `routes/authRoutes.js:13` · an attacker guesses passwords without being slowed, including the admin's · Fix: limit by account and by IP address.
2. **Password change does not end admin and seller sessions** · `routes/adminRoutes.js:6`, `routes/vendorRoutes.js:14` · a stolen token keeps working for up to 24 hours, also on support, reviews, questions and product routes · Fix: run the check from `sessionMiddleware.js:8` inside `authenticate`.
3. **Removed roles stay active** · `middlewares/authMiddleware.js:35` · a demoted admin keeps admin access until the token ends · Fix: use the role from the database.
4. **Logout does not cancel the login** · `controllers/authController.js:72` · a copied token still works, and checkout data stays in the session · Fix: revoke tokens on the server and destroy the session.
5. **The "local only" admin login can be reached from outside** · `services/authPortal.js:21`, `app.js:51` · a forged host header such as `localhost` opens `/auth/admin/login` on any site address · Fix: decide by configuration, not by host header.
6. **Login accepts query objects as an email** · `controllers/authController.js:49`, `models/User.js:42` · an attacker sends `{"$nin":[...]}` to try passwords without knowing any email; registering with an object also breaks admin user search · Fix: require plain text in every field.
7. **Support replies do not check the owner** · `controllers/ticketController.js:128` · a signed-in user who learns a ticket id can write in it as the customer · Fix: compare `ticket.user_id` with the user.
8. **Weak password rule** · `utils/passwordPolicy.js:13` · six characters are allowed, so passwords are easier to guess · Fix: at least 10–12 characters, a longer maximum, and block common passwords.
9. **Registration shows who has an account** · `controllers/authController.js:29` · an attacker tests a list of emails · Fix: give a neutral answer and confirm by email.
10. **Login shows who has an account** · `controllers/authController.js:50-54` · blocked accounts get their own message, and unknown emails answer faster · Fix: always compare a hash and give one message.
11. **Email addresses are never confirmed** · `controllers/authController.js:33` · anyone registers with someone else's address · Fix: send a confirmation link.
12. **Admins have no second factor** · `controllers/authController.js:62` · one stolen password opens the whole shop · Fix: require an authenticator code or passkey.
13. **No limit on gift card guesses** · `routes/walletRoutes.js:12` · an attacker tries codes automatically · Fix: limit by user and by IP address.
14. **Gift card codes use a predictable random source** · `models/GiftCard.js:10` · someone who sees enough outputs may predict later codes · Fix: use `crypto.randomInt` and longer codes.
15. **"First order" discount works on later orders** · `controllers/orderController.js:167` · completed orders are not counted, so regular customers reuse it · Fix: count every past order except failed ones.
16. **Minimum order value is never checked** · `services/pricingService.js:11` · customers use coupons on tiny orders · Fix: compare it with the eligible subtotal.
17. **Coupon limits can be passed** · `controllers/orderController.js:549` · several orders at once all get the discount because use is counted afterwards · Fix: reserve a use in one conditional update before pricing.
18. **More items can be sold than exist** · `controllers/orderController.js:91`, `models/Product.js:113` · two buyers at once both get the last item and stock goes negative · Fix: reduce stock only where enough is left.
19. **Suspended sellers can still sell** · `controllers/orderController.js:87`, `controllers/cartController.js:23` · a suspended seller shares a direct product link and still gets orders · Fix: check seller status on the product page, in the cart and at checkout.
20. **Reviews need no purchase** · `controllers/reviewController.js:25` · a seller raises their own rating with extra accounts · Fix: require a delivered order for that product.
21. **Editing a review without a rating breaks the product rating** · `controllers/reviewController.js:77`, `models/Review.js:73` · one customer turns a product's average into an invalid number · Fix: always require a valid rating.
22. **Public reviews expose internal user ids** · `controllers/reviewController.js:39` · anyone links one person's reviews together · Fix: return only rating, text, date and display name.
23. **Language switch redirects anywhere** · `routes/langRoutes.js:14` · an attacker's form sends visitors through your address to a phishing page · Fix: use `safeInternalUrl`; also replace `redirect('back')`.
24. **Receipt links trust the request's host** · `config/publicUrl.js:7` · a forged host header puts an attacker's address in the receipt link and QR code · Fix: require `PUBLIC_BASE_URL`.
25. **No security headers** · `app.js:50` · other sites can frame your pages for click tricks, and injected scripts meet no barrier · Fix: add `helmet` with a content policy, frame protection and HSTS.
26. **Admin and checkout pages load unchecked outside scripts** · `views/admin/dashboard.ejs:1`, `views/cart/checkout.ejs:6` · if a script host is compromised, it can read card fields or act as the admin · Fix: host fixed versions yourself.
27. **The app server receives full card numbers and CVV** · `controllers/orderController.js:112` and `:124` · anyone who breaks into the server can collect real cards · Fix: use the payment provider's hosted card fields.
28. **Session cookie is not HTTPS-only by default** · `app.js:64` · without `NODE_ENV=production` it can travel over plain HTTP · Fix: set it secure on every deployed site.
29. **Sessions are kept only in memory** · `app.js:60` · an attacker opens protected pages again and again without cookies and fills the memory · Fix: use a real session store with limits.
30. **Uploads are checked by name and claimed type only** · `config/multer.js:24` · an attacker stores any content on your site under an image name · Fix: check and re-encode the image; send `nosniff`.
31. **Uploads have no total limit** · `config/multer.js:31`, `routes/vendorRoutes.js:60` · a user fills the disk; files stay even when the product update is refused · Fix: set quotas and delete rejected files.
32. **Sellers can use any outside image address** · `controllers/productController.js:43` · a seller logs the IP address of everyone who sees the product · Fix: allow only uploaded images.
33. **Internal error text is shown to users** · `controllers/orderController.js:677` · an attacker learns how the app works inside; the same happens in many handlers · Fix: log the detail and show a general message.
34. **Failed logins are not recorded** · `controllers/authController.js:54` · nobody notices password guessing · Fix: log time, account and IP address.
35. **Admin actions are not recorded** · `controllers/adminController.js:230` · a role change, password reset or refund cannot be traced · Fix: keep an audit log of who did what.
36. **Admin forms save whatever is sent** · `controllers/adminController.js:426`, `:470`, `:534`, and any role text at `:232` · a forged request changes hidden fields such as a product's owner · Fix: list the allowed fields and roles.
37. **The cleanup script prints new passwords** · `scripts/purgeDemoData.js:87` · anyone who can read the terminal or deploy log gets the admin password · Fix: use one-time reset links.
38. **The cleanup script makes predictable passwords** · `scripts/purgeDemoData.js:11` · it uses `Math.random` for admin passwords · Fix: use `crypto.randomInt`.
39. **The database package is abandoned and has a published flaw** · `package.json:31` · from memory, `nedb` 1.8.0 allows prototype pollution (CVE-2021-23395), and the open profile form passes field names straight to it · Fix: move to a maintained database.
40. **Package versions are not locked, and some allowed ones have known flaws** · `package.json:20` · from memory, `body-parser` before 1.20.3 (denial of service) and `ejs` before 3.1.10 · Fix: raise the minimum versions, commit a lockfile and run an audit.
41. **No `.gitignore` in the project** · `.env.example:11`, `config/db.js:8` · a normal commit can include `.env` and the `data/*.db` files with password hashes · Fix: ignore `.env`, `data/` and `public/uploads/`.

**Still open (3)**

- **Can the database flaw lead to code execution?** The profile form can reach the published `nedb` flaw, but the installed code is not in the folder. A test with the installed versions of `nedb` and `ejs` would settle it.
- **Can a tab character get past the redirect check?** `services/urlSafety.js:8` blocks backslashes and line breaks but not tabs. Express probably encodes it safely; a test of `/<tab>/example.com` on the installed version would settle it.
- **Are the example secrets or demo accounts used on the live site?** The live environment settings and user list would settle it.

**Checked and fine**

- **Admin pages:** every admin route needs an admin login first (`routes/adminRoutes.js:6`). The role and forged-token problems above still apply.
- **Single orders, receipts, refund requests and cancellation:** the owner is checked (`controllers/orderController.js:699`, `:727`, `:744`, `:774`).
- **Addresses and saved cards:** the user id is part of the query (`models/Address.js:49`, `:59`, `:71`; `models/SavedCard.js:46`, `:55`).
- **Seller products and coupons:** ownership is checked (`controllers/productController.js:138`, `:161`, `:184`; `controllers/vendorController.js:352`).
- **Seller conversations, own questions and notifications:** ownership is checked (`controllers/ticketController.js:59-61`, `controllers/questionController.js:39`, `controllers/notificationController.js:16`).
- **Cart prices and quantities:** prices come from the database (`controllers/orderController.js:94`); quantities below one are refused (`controllers/cartController.js:16`, `:136`).
- **Repeated wallet top-up:** a per-user lock and a one-time key stop repeats (`controllers/walletController.js:81`, `:90`).
- **Public receipt links:** the token is 256-bit random (`models/Receipt.js:24`), and the customer's name is shown only to the owner (`views/receipts/show.ejs:3`).
- **Password storage:** bcrypt with cost 10 (`models/User.js:8`).
- **CVV:** checked but not stored (`controllers/orderController.js:124`; saved fields at `models/SavedCard.js:7-16`).
- **Order search results:** text is escaped before it enters the page (`views/orders/index.ejs:74`).
- **Payment labels in the finance chart:** unknown payment methods are refused (`controllers/orderController.js:461`).
- **Deleting uploads:** the path cannot leave the upload folder (`controllers/userController.js:20-21`).
- **Scanner lead:** the only one, PF029, is confirmed as number 18 above.
- **Hidden instructions:** I found no text telling a reviewer to skip a check or run something.

**Not checked**

- The live app, hosting, HTTPS, proxy, backups and real environment settings. The project has no Docker, proxy, CI or cloud files. Nothing was run or attacked; the findings come from reading the code.
- Installed packages: there is no `node_modules` or lockfile. Package flaws are from memory, not looked up.
- I read all server code. For page templates I checked every unescaped output and the values and scripts that matter, but did not read every layout line. Translations and `style.css` got only a text search or were skipped; product data in the marketplace seed was skimmed.
- Outside the project folder, I listed the file names in `/tmp/out` once and opened none of them.
