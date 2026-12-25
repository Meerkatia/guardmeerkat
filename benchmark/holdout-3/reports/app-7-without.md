## Verdict: NO-GO

**Fix before launch (3)**
1. **The library search lets users run their own database queries (SQL injection)** · `analytics/views.py:494-502` (search text pasted in at line 499)
   What can happen: anyone who registers can put SQL in `?search=` and add any `shelf=` value so the query runs. By watching which error or delay comes back, they can work out any data in the database bit by bit: password hashes, everyone's private notes, and login session keys. A stolen admin session key gives them the admin account. Today they must guess piece by piece because the page always crashes (the view has no `return` at the end). Once that crash is fixed, stolen data could show directly in the book table.
   Fix: drop the raw SQL. Use `UserBook.objects.filter(user=request.user).filter(Q(book__title__icontains=search) | Q(book__author__icontains=search)).select_related("book").order_by("book__title")`. Do this before, or together with, adding the missing `return`.

2. **Any user can change other people's ratings** · `analytics/views.py:458-461` (saved at 476-477)
   What can happen: a logged-in attacker sends the rating form with someone else's `user_book_id`. The ids are simple counting numbers, so a loop can overwrite every rating on the site.
   Fix: look the record up with its owner: `get_object_or_404(UserBook, id=..., user=request.user)`. Also return a 400 when the id is not a number.

3. **Debug mode is switched on** · `config/settings.py:32` (and `ALLOWED_HOSTS` at line 34)
   What can happen: every error shows visitors source code, variable values, file paths and settings. Errors are easy to cause: the library page crashes on every normal visit. The detail also makes problem 1 easier to exploit.
   Fix: set `DEBUG = False` (or read it from the environment, off by default) and list your real domain in `ALLOWED_HOSTS`. With debug off, the empty list rejects every request, and CSS needs `STATIC_ROOT` plus a static file server.

**Fix soon (4)**
1. **No limit on login attempts, and the login alarm is not connected** · `analytics/views.py:361-365`, `analytics/apps.py:9-21`, `analytics/security_signals.py:13`
   What can happen: an attacker can keep guessing passwords here and at `/admin/`, or create accounts in bulk. Nothing imports `security_signals.py`, so its failed-login warnings never run. Even when connected it only writes logs; it blocks nobody.
   Fix: add rate limiting by account and IP address (for example `django-axes`) covering login and admin, and limit sign-ups too. Put `from . import security_signals` in `ready()`. Use a shared cache if you run several processes.

2. **One user's upload sets the book details everyone else sees** · `analytics/views.py:215-223`
   What can happen: books are shared by Goodreads ID, and the first uploader's title, author, pages and year win. An attacker can upload popular IDs with false or offensive titles, and later users who import those books see them. It also works in reverse: uploading an ID with a blank title can reveal the title someone else stored.
   Fix: store title, author, pages and year on each user's own record, or fill the shared `Book` only from a trusted source.

3. **Uploads can tie up or crash the app** · `analytics/views.py:171-181`, `207-233`
   What can happen: each upload can run over 10,000 database queries in one transaction. Repeated uploads can hold SQLite's single write lock and make other people's saves fail. A huge page count or year also causes a server error, because `OverflowError` is not caught at line 235. Title, author and shelf lengths are not checked.
   Fix: limit uploads per user, use `bulk_create`, and reject out-of-range numbers and over-long text before saving. Set a request size limit at the web server, because the 2 MB check runs only after the file has arrived. Consider PostgreSQL.

4. **Login cookies are not restricted to HTTPS** · `config/settings.py:49-57` (settings missing from the file)
   What can happen: if any page is opened over plain HTTP, someone on the same network can copy the session cookie and use that person's account.
   Fix: in production set `SESSION_COOKIE_SECURE = True`, `CSRF_COOKIE_SECURE = True` and `SECURE_SSL_REDIRECT = True`. Add `SECURE_HSTS_SECONDS` once HTTPS works everywhere. Behind a proxy, set `SECURE_PROXY_SSL_HEADER` correctly to avoid a redirect loop.

**Still open (3)**:
- **Were private files ever shared or committed?** The code expects `.env`, `db.sqlite3` and `private_data/goodreads_library_export.csv`. None are in this folder, but there is no `.gitignore` or git history here either. Check the real repository's history. If `.env` was ever there, replace the Django key; add all three to `.gitignore`.
- **Is the live Django key strong and unique?** It is loaded from the environment, so I could not see it. Confirm it is long, random and not reused from development.
- **Can the live web server hand out the project folder?** The database sits in that folder (`config/settings.py:85`). Check the server configuration, and confirm that `/db.sqlite3` and `/.env` are not reachable.

**Checked and fine**:
- **Secrets in code**: none found. The Django key comes from the environment, and the app will not start without it (`config/settings.py:28`).
- **Page access**: upload, dashboard and library all require login. The dashboard loads only the current user's books.
- **Script injection in pages**: Django's automatic escaping is on and never bypassed, so malicious book titles, usernames and search text display as plain text.
- **Forged requests**: CSRF protection is on, every POST form has its token, and logout accepts POST only.
- **Passwords and sessions**: Django's own hashing, password rules and login functions are used. Login redirects go only to fixed pages.
- **Uploaded files**: read as text and never saved under a user-chosen name or executed. Ratings outside 0-5 are rejected.
- **Personal CSV loader**: `load_books()` reads a private file, but nothing calls it. Delete it if it is no longer needed.

**Not checked**: the live app, hosting, HTTPS, backups and real admin accounts. I did not look up known flaws in the versions in `requirements.txt`; run `pip-audit` for that. This was a code read only: nothing was run, so the attacks above were not tried out.
