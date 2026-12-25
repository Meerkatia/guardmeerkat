## Verdict: NO-GO

Found by reading the code only; no attack was run. "Free account" means anyone who signs up as a customer or vendor. Both sign-ups are open to everyone.

**Fix before launch (14)**
1. **Public debug page hands out the login keys** · `routes/debugRoutes.js:9-25` (switched on at `app.js:146`)
   What can happen: anyone opens `/debug/config` without logging in and gets the full key that signs logins, plus the session key. With a free account they forge an admin login and control the whole site. `/debug/settings` and `/debug/stats` are open too.
   Fix: delete the debug routes and the line that loads them. Then change `JWT_SECRET` and `SESSION_SECRET` if this version was ever online.

2. **Any user can make themselves admin** · `routes/userRoutes.js:30` and `models/User.js:74`
   What can happen: the profile form saves every field it is sent. A user adds `role=Admin`, logs in again through the admin address and is an admin. They can also overwrite their stored email or password hash directly.
   Fix: save only `full_name` and `bio` from this form, and check that both are text.

3. **A vendor can run code in the admin's browser** · `views/admin/dashboard.ejs:1` (data from `controllers/adminController.js:96-114`)
   What can happen: product names and categories are placed unescaped inside a script. A vendor puts `</script><script>...` in the category, orders the product once themselves, and the code runs when an admin opens the dashboard. It can create a new admin account.
   Fix: escape `<` as `\u003c` in every `<%- JSON.stringify(...) %>` (also `views/admin/finance.ejs:67-87`), and accept only categories from your own list.

4. **Other websites can act as a logged-in user** · `services/authSession.js:33` (no anti-forgery check anywhere in the app)
   What can happen: login cookies are sent with requests from any site. If an admin visits a malicious page in a browser that allows third-party cookies, that page can silently submit "create admin user". The same works for customer and vendor actions.
   Fix: set `sameSite: 'lax'` and add a CSRF token to every form and request that changes something.

5. **Any customer can read everyone's orders** · `controllers/orderController.js:669-672`
   What can happen: the search filter from the browser can overwrite the "only my orders" rule. Sending `{"filter":{"user_id":{"$gt":""}}}` returns all customers' addresses, phone numbers and purchases.
   Fix: accept only a plain text order number or status, build the query on the server, and set `user_id` last.

6. **Payments are fake, so goods and wallet money are free** · `services/cardSimulator.js:51`, `controllers/orderController.js:75-79` and `:610`
   What can happen: almost any made-up card number that passes the basic number check is accepted. Google Pay and Apple Pay succeed with no payment at all. The SMS code is one fixed value written in the code. The same fake cards add up to 10,000 ₼ per top-up to a wallet.
   Fix: connect a real payment provider and mark orders paid only after its server confirms. Until then, turn off these methods and wallet top-up (`controllers/walletController.js:81`).

7. **A vendor coupon can create wallet money** · `services/pricingService.js:42`, `controllers/vendorController.js:331-339`, `controllers/orderController.js:169` and `:523`
   What can happen: a vendor sends a "first order" coupon worth 1000% (only the browser checks the limit). The order total becomes negative, and paying by wallet adds that amount to the buyer's balance.
   Fix: on the server allow only known coupon types and 1–100% (or a sensible fixed amount). Never let a discount exceed the subtotal, and refuse negative totals.

8. **Cash-on-delivery orders pay cashback before any cash arrives** · `controllers/orderController.js:191-192`, `:468` and `:548`
   What can happen: an attacker lists a very expensive product as a vendor and orders it as a customer with cash on delivery. They get 3% (the default rate) as spendable wallet money without paying. Cancelling later only leaves a throwaway account in debt.
   Fix: keep these orders unpaid until the cash is collected, and give cashback only after confirmed payment and the return period.

9. **Pay for a cheap cart, receive an expensive one** · `controllers/orderController.js:615-641`
   What can happen: a buyer starts a cheap order that asks for an SMS code, adds expensive items to the cart, then enters the code. The order gets the new items at the old price.
   Fix: save the items and prices with the order before the code step, and use that saved list instead of the current cart.

10. **One gift card can be used many times** · `controllers/walletController.js:59-69`
    What can happen: the card is checked, the code waits 0.8 seconds, and only then is the card switched off. Several requests sent milliseconds apart each add the full value.
    Fix: first switch the card off in one database step that requires `is_active: true`. Add money only if that step changed a card, and remove the wait.

11. **Any logged-in user can delete any review** · `controllers/reviewController.js:46-56`
    What can happen: review IDs are public at `/reviews/<product>`. A vendor can wipe a rival's good reviews or their own bad ones.
    Fix: add the same owner-or-admin check that `updateReview` already has at line 72.

12. **A vendor can answer questions for another shop** · `controllers/vendorController.js:452-462`
    What can happen: an attacker asks a question on a rival's product, gets its ID from `/questions/mine`, and answers it from their own vendor account. The fake answer, such as "pay to this number", appears on the rival's product page.
    Fix: refuse unless `question.vendor_id === req.user.id`.

13. **The app accepts publicly known login keys** · `config/security.js:7-12`, `.env.example:5` and `:11-12`
    What can happen: without `NODE_ENV=production`, missing keys are replaced by ones written in the code (`develo...`). The example file holds the same values, and they are accepted even in production. Anyone who knows them can forge an admin login.
    Fix: refuse to start when a key is missing, short or equal to an example value. Use long random keys and set `NODE_ENV=production`.

14. **Demo admin and vendor accounts share one password from the example file** · `seed.js:97-103`, `scripts/seedMarketplaceDemo.js:68-73`, `.env.example:14`
    What can happen: if the live database was seeded with the example password (`ShopNe...`), anyone who has seen that file can log in as `admin@shopnexus.cyou`.
    Fix: do not seed the live site. Remove these accounts, or give each its own random password. `scripts/purgeDemoData.js:86-93` prints new passwords in plain text, so do not run it where output is logged.

**Fix soon (13)**
1. **Old logins survive a password change or demotion** · `middlewares/authMiddleware.js:35`, `routes/adminRoutes.js:6`, `routes/vendorRoutes.js:10-75`
   What can happen: a stolen admin or vendor login keeps working for up to 24 hours after the password is changed. A demoted admin keeps admin rights for the same time.
   Fix: always take the role from the database, and do the password-change check inside `authenticate` so every page gets it.

2. **Unlimited password guessing** · `routes/authRoutes.js:13-21`, `controllers/authController.js:48-49`
   What can happen: an attacker can try passwords endlessly. The email field also accepts database operators such as `{"$gt":""}`, so they can test passwords without knowing an email.
   Fix: limit tries per account and per IP on login, registration, gift cards and the SMS code. Reject any email or password that is not plain text.

3. **Wallet money can be spent or refunded twice** · `controllers/orderController.js:194-198` and `:523`, `:778-814`
   What can happen: two checkouts sent together from two sessions can both pass the balance check, but only one is charged. Two cancels sent together may refund twice.
   Fix: change balances in one database step that also checks there is enough money, and move the order to `CANCELLED` before refunding.

4. **The same order can be refunded more than once** · `controllers/orderController.js:749-760`, `controllers/adminController.js:788-871`
   What can happen: a customer files several refund requests for one order. Each one an admin approves pays out again.
   Fix: allow one open refund per order. On approval, require the refund to be `PENDING` and the order not already refunded.

5. **Users can write into other people's support tickets** · `controllers/ticketController.js:118-128`
   What can happen: anyone who gets a ticket ID can add messages that look like they came from its owner. IDs are long and random, so this needs a leaked ID.
   Fix: refuse unless `ticket.user_id === req.user.id`, and refuse vendor–customer chats on this route.

6. **Coupon rules are not enforced** · `controllers/orderController.js:167`, `services/pricingService.js:11-52`
   What can happen: "first order" coupons work again and again, because paid orders are not counted. The minimum order value is never checked.
   Fix: count all orders that were not cancelled, and check `min_order_value` on the server.

7. **Fake reviews** · `controllers/reviewController.js:17-25`
   What can happen: a vendor makes free customer accounts and rates products nobody bought.
   Fix: accept a review only from a customer with a delivered order for that product.

8. **Language switch can send visitors to any website** · `routes/langRoutes.js:14-15`
   What can happen: a form on a malicious page goes through your address and lands on a fake login page.
   Fix: use the existing `safeInternalUrl` function here.

9. **No browser protection headers, and outside scripts on sensitive pages** · `app.js:50-57`, `views/cart/checkout.ejs:6`, `views/admin/dashboard.ejs:1`
   What can happen: another site can show your admin pages in a hidden frame and trick clicks. If the outside script host is hacked, its code runs on checkout and admin pages.
   Fix: add `helmet` with framing blocked and a content policy. Host Tailwind and Chart.js files yourself.

10. **Sessions are kept only in memory** · `app.js:60-65`
    What can happen: a bot opening protected pages creates endless sessions and can use up the server's memory. A restart loses all checkout sessions.
    Fix: use a real session store with expiry, such as Redis, plus request limits.

11. **Sign-up does not check its input** · `controllers/authController.js:22-33`
    What can happen: people can register with someone else's email, because it is never confirmed. Sending a name that is not text breaks the admin user search.
    Fix: check types, length and email format, store emails in lower case, and confirm them by mail.

12. **Vendors can load product pictures from any address** · `controllers/productController.js:43`
    What can happen: a vendor's own server sees the IP address of everyone who views the product, and the picture can be swapped later.
    Fix: ignore `image_url` from the form and use only uploaded files.

13. **Old database package and no locked versions** · `package.json:19-33`
    What can happen: `nedb` is no longer maintained, so holes stay open. Without a lock file, each install can bring different code.
    Fix: move to a maintained database, commit a lock file and run `npm audit`.

**Still open (5)**:
- **Real keys and mode on the server:** no `.env` was in the folder. Check that both keys are new and random and that `NODE_ENV=production` is set.
- **Demo accounts in the live database:** no data files were in the folder. Look for `admin-demo`, `vendor-demo`, `customer-demo` and `vendor-brand-*`.
- **Whether problem 2 can damage the whole server:** from memory, `nedb` 1.8.0 has a known flaw with field names like `__proto__.x`, and the profile form passes them on. An `npm audit` and a test on a copy would settle it. The fix for problem 2 closes this path.
- **Keys or customer data in Git history:** there was no history and no `.gitignore` in the folder. Search the real repository for `.env` and `data/*.db`.
- **HTTPS and proxy setup:** the app trusts one proxy (`app.js:51`). Check that it can only be reached through that proxy and that HTTPS is forced.

**Checked and fine**:
- **Passwords:** stored with bcrypt, and sign-up itself cannot choose the admin role.
- **Admin pages:** all sit behind one admin check (`routes/adminRoutes.js:6`), though problems 1, 2 and 13 get around it.
- **Ownership:** single orders, addresses, saved cards, notifications, vendor chats, own questions, product edits and vendor coupon deletion all check the owner.
- **Receipts:** public links use a long random code and hide the customer's name.
- **Card data:** only the last 4 digits, brand and expiry are stored; the full number and CVV are not.
- **Uploads:** only JPG, PNG and WEBP names, 5 MB at most, with new file names, so an upload should not run as a page or script.
- **Page output:** apart from the admin dashboard, user text is escaped. The order search page also escapes what it inserts.
- **Cart prices:** taken from the database, not the browser, and quantities must be 1 or more.
- **Wallet top-up:** repeated clicks are blocked by a one-time key and a lock.

**Not checked**: the live site, server, hosting, DNS and backups; the installed packages and their known holes (none were in the folder); real data and Git history. Translation files were only searched, not read line by line. A few page templates were only searched for unsafe output. No attack was tried.
