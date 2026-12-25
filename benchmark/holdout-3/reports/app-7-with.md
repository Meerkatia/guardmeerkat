## Guardmeerkat: NO-GO

**Fix before launch (3)**
1. **The library search lets a user run their own database query (SQL injection)** · `analytics/views.py:499` (run at 502, 510-513) · agent review
   What can happen: an attacker signs up (registration is open), opens `/library/?search=<SQL>&shelf=read` with a quote in the search text, and the attacker gets to query the whole database: password hashes, live session keys (enough to take over an admin's session) and everyone's private notes. The page crashes after the query today (Fix soon 4), so answers must be read one piece at a time from different errors or delays. Once the page is repaired they could show up directly in the table.
   Fix: drop the raw SQL. Use `UserBook.objects.filter(user=request.user).filter(Q(book__title__icontains=search) | Q(book__author__icontains=search)).select_related("book")`.
2. **Any user can change another user's ratings** · `analytics/views.py:458` · agent review
   What can happen: an attacker posts someone else's `user_book_id` (simple counting numbers) with a rating, and the attacker gets to overwrite that person's rating, one by one for the whole site. Being signed in is checked; owning the row is not.
   Fix: add the owner to the lookup: `get_object_or_404(UserBook, id=..., user=request.user)`.
3. **Debug mode is switched on in the code** · `config/settings.py:32` · PF012 (the scanner points at line 29)
   What can happen: an attacker opens a wrong address or triggers an error, and the attacker gets a detailed page with the site's routes, or source snippets, variables, file paths and settings (Django masks values whose names look secret). It also makes the SQL hole above easier to use.
   Fix: read `DEBUG` from the environment, default it to `False`, and list your real domain in `ALLOWED_HOSTS` (empty at line 34).

**Fix soon (16)**
1. **No limit on sign-in attempts** · `analytics/views.py:361` and `config/urls.py:22` · an attacker can keep guessing passwords on the site and admin logins · Fix: limit by account and by IP, for example with django-axes, on both.
2. **Failed sign-ins are never recorded** · `analytics/apps.py:21` · `ready()` only does `pass` and nothing imports `security_signals.py`, so its logging and five-failures alert never run and guessing goes unnoticed · Fix: import `security_signals` in `ready()`.
3. **One user's upload sets book details for everyone** · `analytics/views.py:215` · whoever first imports a Goodreads ID chooses its title, author, pages and year, so an attacker can plant false or abusive text in other people's libraries · Fix: keep imported details per user, or fill the shared table from a trusted source.
4. **The library page always crashes when opened** · `analytics/views.py:509` · `library_view` ends without returning a page, so every normal visit is a server error, and with debug on it opens the debug page · Fix: return `render(request, "analytics/library.html", ...)`.
5. **Cookies are not limited to HTTPS** · `config/settings.py:49` (settings absent) · someone on the same network can capture a session cookie sent over plain HTTP and take over the account · Fix: set `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE` to `True`.
6. **HTTPS is not enforced** · `config/settings.py:50` (settings absent) · an attacker on the network can keep a visitor on plain HTTP and read their password · Fix: set `SECURE_SSL_REDIRECT` and `SECURE_HSTS_SECONDS`.
7. **No Content Security Policy** · `config/settings.py:49` (absent) · if a script-injection bug ever appears, nothing in the browser limits what the script does · Fix: add a CSP header.
8. **Admin login needs only a password** · `config/urls.py:22` · one guessed or stolen staff password opens all user data at the default `/admin/` address · Fix: add a second factor and restrict who can reach it.
9. **Upload size is checked too late** · `analytics/views.py:120` · Django has already received the whole file before the 2 MB check, so an attacker can send huge files and fill the disk · Fix: cap request size in the web server or an early upload handler.
10. **No limit on how often people import** · `analytics/views.py:104` · repeated 5,000-book imports with new IDs grow the shared book table forever and hold SQLite's write lock, blocking other users · Fix: limit imports per user and clean up unused books.
11. **No limit on creating accounts** · `analytics/views.py:326` · a script can create accounts in bulk, each able to reach the holes above · Fix: rate-limit registration and verify email or add a challenge.
12. **Sign-up shows which usernames exist** · `analytics/views.py:327` · an attacker tries names, sees "already exists", and gets a list to guess passwords for · Fix: rate-limit it, or register by email with a neutral reply.
13. **Users cannot change or reset their password** · `analytics/urls.py:5` · someone whose password is stolen cannot shut the thief out · Fix: add Django's password change and reset views.
14. **Emails are printed to the server console** · `config/settings.py:130` · nothing sends mail yet, but once reset is added, anyone who reads the logs gets working reset links · Fix: use a real mail service in production.
15. **Private notes are kept without a use and open to staff** · `analytics/views.py:232`, `analytics/admin.py:17` · no user page shows the notes, yet any staff member with access to these records can read them in admin and they widen any leak · Fix: stop importing them, or hide the field in admin.
16. **No `.gitignore` for secrets and user data** · `config/settings.py:20`, `config/settings.py:85` · `.env`, `db.sqlite3` and `private_data/` belong inside the project folder, so one careless commit gives repository readers the signing key and user data · Fix: ignore all three.

**Still open (4)**:
- Published flaws in the pinned packages (`requirements.txt:1-9`): I know of none for these exact versions from memory, which proves nothing. An online `pip-audit` would settle it.
- How the site is served: no production server is listed in `requirements.txt` and there is no Docker or proxy file. If it runs on `manage.py runserver`, that is a development server. The deploy setup would settle it.
- Whether `.env`, the database or `private_data/` was ever committed: this copy has no git history. Checking the real repository would settle it.
- Whether `DJANGO_SECRET_KEY` is long and random: no `.env` is in this copy. Checking the live value privately would settle it.

**Checked and fine**:
- Signing key: safe because it must come from the environment, with no fallback, at `config/settings.py:28`. I saw no keys or default accounts in the files.
- Sign-in checks: upload, dashboard and library are safe from anonymous visitors because of `@login_required` at `analytics/views.py:102`, `267` and `449`.
- Whose data is read or replaced: the dashboard and import use only the signed-in user's rows, at `analytics/views.py:248-250` and `210-212`.
- Forged form posts from other sites: `CsrfViewMiddleware` at `config/settings.py:53`; logout is POST-only at `analytics/views.py:429`.
- Stored script injection: Django's automatic escaping is on (`config/settings.py:63`), and no template turns it off.
- Framing by other sites: `XFrameOptionsMiddleware` at `config/settings.py:56`.
- Passwords: Django's default hashing, with password rules at `config/settings.py:93-106`.
- Sessions: login and logout use Django's own functions, which renew and clear the session (`analytics/views.py:331`, `365`, `431`).
- Redirects: all go to fixed page names, for example `analytics/views.py:368-370`; `next` is not used.
- Uploaded files: read in memory at `analytics/views.py:136`, never saved under the user's file name; at most 5,000 books at line 200.
- Ratings: kept to 0-5 on the server at `analytics/views.py:168` and `473`.
- Log forging: the failed-login code logs a keyed hash, not the typed name, at `analytics/security_signals.py:23-31`.
- Not present in this app: payments, AI tools, server-side fetching, shell commands, exports.

**Not checked**: the live app (nothing was run, so the findings come from reading the code), the source of the dependencies, the real environment values, the hosting, database and backup setup, and git history. `style.css` was only searched for outside links, not read in full.
