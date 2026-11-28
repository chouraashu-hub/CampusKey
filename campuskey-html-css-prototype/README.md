# CampusKey — Sign-up & Login (HTML + CSS + optional Flask backend)

A beginner-friendly **student project**. Clean, modern, responsive layout that
works on phones and computers, in **two modes**:

1. **Pure static prototype (no backend):** `signup.html`, `login.html`,
   `dashboard.html`, `styles.css`, optional `script.js`. Open files directly.
   *Visual only.*
2. **Optional Flask + SQLite backend (`app.py`):** real accounts, hashed
   passwords, sessions, CSRF, protected dashboard, and **the signed-in
   person's actual name/email shown on the dashboard**. Server-side templates
   in `templates/`, assets in `static/`. See [Backend](#optional-flask--sqlite-backend).

> **Important — not a production-secure login system.**
> The **pure HTML/CSS pages** cannot create real accounts, verify passwords,
> store users, manage sessions, or protect a dashboard; nothing is sent or
> saved; their buttons are navigation links. The optional `app.py` backend
> adds real local accounts/sessions, but is still a **teaching project**, not
> production. **Never** treat client-side JavaScript as security.

---

## What's inside

| File | Purpose |
| --- | --- |
| `signup.html` | Sign-up page: **name**, **email**, **password** fields + example message areas |
| `login.html` | Login page: **email**, **password** fields + example message areas |
| `dashboard.html` | Simple dashboard design shown after login (**preview only, not protected**) |
| `styles.css` | **One shared stylesheet** for all three pages |
| `script.js` | **Optional** progressive-enhancement script (show/hide password); not required |
| `app.py` | **Optional Flask + SQLite backend**; real accounts, sessions, CSRF, protected dashboard, real name on dashboard |
| `templates/` | Backend Jinja templates (`signup`, `login`, `dashboard`, `_messages`, `error`) |
| `static/` | Backend copy of `styles.css` + `script.js` |
| `requirements.txt` | Backend dependency (`Flask>=3.1,<4`) |
| `README.md` | This guide |

Static mode needs no build/packages. Backend mode needs Flask (`pip install -r requirements.txt`).

---

## Requirements

- Any modern web browser (Chrome, Edge, Firefox, Safari).
- **Static mode:** no JavaScript required; no backend; no database; no server.
  Optional `script.js` adds a non-essential show/hide-password toggle.
- **Backend mode:** Python 3 + Flask; SQLite (standard library); local
  `campuskey.db`. No frontend build.

---

## How to open locally

### Option 1 — Double-click (easiest)

1. Open the `campuskey-html-css-prototype` folder.
2. Double-click **`signup.html`**.
3. It opens in your default web browser.

You can right-click any `.html` file → **Open With** → choose Chrome, Safari,
Firefox, or Edge. You can also open `login.html` or `dashboard.html` directly.

### Option 2 — From the terminal

**macOS**

```bash
cd "campuskey-html-css-prototype"
open signup.html
```

**Windows**

```bat
cd campuskey-html-css-prototype
start signup.html
```

**Linux**

```bash
cd campuskey-html-css-prototype
xdg-open signup.html
```

### Option 3 — Optional local server (still no backend)

If your editor offers one, you can serve the folder statically. Example:

```bash
cd "campuskey-html-css-prototype"
python3 -m http.server 8000
# then open http://localhost:8000/signup.html
```

This only serves the static files; it still does **not** add real
authentication. VS Code’s **Live Server** extension also works.

> **Tip:** Keep all files in the **same folder**. Pages use relative links
> (`styles.css`, `login.html`, `signup.html`, `dashboard.html`), so moving one
> file out of the folder can break styling or navigation.

---

## Page navigation (prototype demo flow)

```
signup.html  ──"Create account"──▶  login.html
      ▲                                 │
      │                                 │ "Log in"
      └──────"Create an account"────────┤
                                        ▼
                                  dashboard.html
                                        │
                                        └──"Log out"──▶ login.html
```

- **Footer links** on every page jump between **Sign up**, **Log in**, and **Dashboard**.
- On the dashboard, **Schedule** and **Profile** jump to sections on the same page.
- In this prototype, **`dashboard.html` can be opened directly** by anyone —
  it is not behind a login check.

### Buttons are links, not real submits

The requirement is a **visual prototype**, so the styled buttons are `<a>`
links (`href="login.html"`, `href="dashboard.html"`, `href="login.html"`),
not `<button type="submit">`. The `<form>` wrappers keep the HTML semantic,
but nothing is submitted or processed.

In a **real** project these would become real forms, for example:

```html
<form action="/signup" method="post">
  <!-- ...fields... -->
  <button type="submit">Create account</button>
</form>

<form action="/login" method="post">
  <!-- ...fields... -->
  <button type="submit">Log in</button>
</form>
```

and a **server** would validate input, hash passwords, store users, issue
secure sessions, and protect the dashboard.

---

## What the design includes

- **Clean, modern layout**: gradient brand panel + white form card on auth
  pages; sticky top bar + cards + panels on the dashboard.
- **Responsive**: single-column stacking on phones/tablets; `@media`
  breakpoints near the bottom of `styles.css`.
- **Accessible forms**: real `<label for="...">`, helpful `placeholder`s,
  `autocomplete` hints, descriptive hint text (`aria-describedby`),
  `inputmode`, `maxlength`, and `required`.
  - `required` / `type="email"` / `minlength` are **usability aids, not security**.
- **Example message areas** (styling only):
  - Collapsible **“Preview example success and error messages”** `<details>`
    blocks on `signup.html` and `login.html` (success / error / info).
  - A visible **success banner** on `dashboard.html`.
  - Reusable `.message`, `.message--success`, `.message--error`,
    `.message--info` CSS classes.
- **Sample dashboard data**: stats, weekly schedule, account details,
  security reminder (clearly marked as sample).
- **HTML comments** in every file explaining each section.
- **Accessibility basics**: skip link, visible keyboard `:focus-visible`
  ring, `prefers-reduced-motion` support, `aria-hidden` decorative icons,
  landmark regions. (Automated tools like Lighthouse/axe are still recommended.)
- **Inline SVG icons** — no external images or icon fonts.
- **No JavaScript required**; optional `script.js` adds a show/hide password toggle.

---

## Customize it

Open **`styles.css`** and edit the **design tokens** at the top:

```css
:root {
  --brand: #4f46e5;
  --brand-dark: #3730a3;
  --accent: #14b8a6;
  --bg: #f3f4f8;
  /* ... */
}
```

Changing `--brand` updates buttons, links, focus rings, and highlights across
all pages. You can also:

- Change the brand name **CampusKey** in each HTML file.
- Replace the sample student details (`Alex Morgan`, `alex@example.com`,
  courses, stats).
- Adjust the `@media` breakpoints near the bottom of `styles.css`.
- Add a **“Confirm password”** field (note: matching it needs JavaScript or a
  backend; HTML/CSS alone can’t check two fields match).

---

## ⚠️ Important: this is NOT actually secure

A browser can display HTML and CSS, but **it cannot safely handle accounts**.
This prototype deliberately does **not**:

- Create accounts
- Check email/password combinations
- Hash or store passwords
- Keep users logged in / manage sessions
- Protect `dashboard.html` from being opened directly
- Send data anywhere
- Prevent CSRF, brute-force, or injection attacks

**Anyone can open `dashboard.html` directly** (e.g. by typing its address or
double-clicking it). A static file has no way to check who is allowed to see
it. **Never** put real passwords or personal data into this prototype.
**Never** store passwords in plain text, in HTML, in CSS, or in browser storage.

### What a real system needs

| Feature | Where it belongs |
| --- | --- |
| Server-side validation | Backend |
| Password hashing (Argon2id or bcrypt) | Backend |
| Database with least-privilege access | Backend / database |
| HTTPS | Server configuration |
| Secure, HttpOnly, SameSite session cookies | Backend |
| CSRF protection | Backend |
| Rate limiting and lockouts | Backend |
| Email verification and password reset | Backend + email service |
| Authorization checks on every protected page | Backend |
| Two-factor authentication (optional) | Backend |
| Client-side validation (optional UX; **not** security) | JavaScript + **still** server-side checks |

### Suggested next step

Learn a backend framework (for example **Flask**, **Express**, **Django**, or
**Rails**) and follow its official **authentication** and **password-hashing**
guidance. The existing sibling project `campuskey-prototype` in this folder is
a Flask + SQLite version you can compare against. Real authentication should
never rely on JavaScript, hidden links, or client-side checks alone.

---

## Note on JavaScript

The core prototype works **with no JavaScript**. Per your request, an
**optional `script.js`** is included as *progressive enhancement*:

- Loaded with `<script src="script.js" defer></script>`.
- Adds a **Show / Hide** button on each password field (flips `type`
  between `password` and `text`; `type="button"` so it never submits).
- **Nothing essential depends on it:** remove the `<script>` tag or run
  with JS disabled and every page, label, placeholder, message area, and
  navigation link still works.
- The button is created in JS, so with JS off no stray button appears.
- **JavaScript cannot provide real security.** It cannot verify passwords,
  create accounts, store users, manage sessions, or protect a page. All
  checks must also happen on a server. Real client-side validation is a
  usability nicety, never a security boundary.

---

## Project ideas for students

- Add a **“Confirm password”** field with matching help text.
- Add a **“Show password”** toggle (needs JavaScript; keep it optional).
- Design a **“Forgot password”** page (still just a mockup without a backend).
- Add a **dark-mode theme** with `prefers-color-scheme`.
- Recreate the same design in a backend framework and connect real forms.
- Run an accessibility check with **Lighthouse** or **axe DevTools**.

---

**Remember:** this project is for practicing **layout, forms, accessibility,
and responsive CSS**. It is a **design prototype** — not a secure
authentication system.

---

## Optional Flask + SQLite backend

Adds a real local backend **in addition to** the pure-static mode above; it
does not delete or modify the original `signup.html`, `login.html`,
`dashboard.html`, `styles.css`, or `script.js`.

### Run it

```bash
cd "campuskey-html-css-prototype"
python3 -m pip install -r requirements.txt
python3 app.py
# open http://127.0.0.1:5000
```

- `python3 -m flask --app app run` also works (`flask` may not be on `PATH`;
  use `python3 -m flask`).
- **No frontend build step.** Jinja templates + static CSS/JS.
- SQLite file `campuskey.db` is created automatically next to `app.py`.
- Environment variables: `SECRET_KEY`, `DATABASE_PATH`, `HTTPS=1`,
  `SESSION...`, `HOST`, `PORT`, `FLASK_DEBUG=1` (dev only; **never** debug on
  a public server). `PASSWORD_HASH_METHOD` (default `pbkdf2:sha256`;
  `scrypt` only where `hashlib.scrypt` exists).
- `.secret_key` is auto-generated (mode `600`) if `SECRET_KEY` is unset.
  **Never commit** `.secret_key`, `campuskey.db`, or real `.env` files.

### What it does

- **Sign up** `GET/POST /signup`: validates name/email/password, stores
  `name`, normalized lowercase `email` (unique), `password_hash`, `created_at`
  in SQLite `users`. **Name is saved exactly as entered** (whitespace
  collapsed; not lowercased).
- **Log in** `GET/POST /login`: verifies email + password against the stored
  hash; generic error; optional "Keep me signed in for 30 days"; starts a
  fresh session; sets `user_id`.
- **Dashboard** `GET /dashboard`: **requires login**; loads the signed-in
  user from the DB and renders the **actual name/email** (not sample data):
  `Welcome back, {{ first_name }}`, `{{ user['name'] }}`,
  `{{ user['email'] }}`, `{{ user['created_at'] }}`, `{{ initials }}`.
- **Log out** `POST /logout` (CSRF): clears session.
- Flash messages; custom 400/404/413/500 pages.

### Why your name was not showing (and how this fixes it)

Your `name` field in the pure-static page is **not read, saved, or tied to a
session**; the original `dashboard.html` used hardcoded sample text
(`Alex Morgan`). `script.js` only toggles password visibility; CSS cannot
read form values. **HTML + CSS + optional client-side JS cannot store users
or know who logged in.** With `app.py`, sign-up `INSERT`s your name and
login stores `user_id` in a signed session; `/dashboard` queries the DB and
renders `{{ user['name'] }}` / `{{ first_name }}`. If you don't see your
name, you're viewing the **static** `dashboard.html`, not the backend at
`http://127.0.0.1:5000`, or you aren't logged in.

### Security & optimization notes (not production-grade)

- Passwords hashed with Werkzeug (`PBKDF2-SHA256` here; `scrypt` when
  `hashlib.scrypt` exists); never stored plain; max length; dummy hash +
  generic error to reduce account-enumeration/timing.
- SQL **parameterized**; `UNIQUE(email)` + explicit index; no string-built SQL.
- CSRF `_csrf_token` on every POST + `hmac.compare_digest`.
- Session: HttpOnly, SameSite=Lax, Secure with `HTTPS=1`, server-side expiry
  (30 min / 30 days), cleared on login/logout, random `SECRET_KEY`.
- `/dashboard` protected server-side; `Cache-Control: no-store` for HTML;
  static CSS/JS `max-age=3600`; security headers + CSP; `MAX_CONTENT_LENGTH`.
- SQLite `WAL`, `busy_timeout`, `foreign_keys`, `temp_store=MEMORY`,
  `cache_size`; one connection per request; `PRAGMA synchronous=NORMAL`;
  no N+1 queries.
- **Still needs for production:** HTTPS, rate limiting/lockouts, email
  verification + password reset, 2FA, CSRF/session review, secure deployment,
  backups, monitoring, least-privilege DB, `SECRET_KEY` secret management.
  **Not** a production identity provider.

**Related:** the sibling `../campuskey-prototype` folder contains a more
complete Flask + SQLite version of the same backend idea with matching
Jinja templates; it is untouched.
