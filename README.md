# IndieMarket

### Vercel url: https://condense-game-site.vercel.app/

SOEN 287 project: A marketplace where indie game developers publish games and players find, buy and review them.
Back end: Python and Flask. Front end: HTML, CSS and a little JavaScript.

## How to run it

You need Python 3.10 or newer.

```bash
python -m venv .venv                  # make a private folder for packages (once)
.venv\Scripts\activate                # Windows.   Mac/Linux:  source .venv/bin/activate
pip install -r requirements.txt       # installs Flask
```

Open `.env` and fill in `SECRET_KEY` (a long random text). To make one:
`python -c "import secrets; print(secrets.token_hex(32))"`

```bash
python app.py         # open http://127.0.0.1:5000
```

## What the site does

| Who | Can do |
|---|---|
| Anyone | Browse games, filter by genre, search, "describe what you want", read feedback, read the community board |
| Logged-in user | Buy a game (demo, no payment). The buyer is given one access code plus a link to the developer's store page, where the code is redeemed; see their library; post on the community board |
| Player who owns a game | Leave structured feedback (rating, difficulty, recommend, optional comment) |
| Developer | Publish, edit and delete **their own** games. They provide a list of access codes (for example Steam keys) and the link to their store page; the dashboard shows sales, earnings (the platform keeps 20%) and how many codes are left. More codes can be added at any time |

**Front end**
- *Valid, semantic HTML5*: `header`, `nav`, `main`, `section`, `article`, `footer`, ordered headings, a skip link. Pages share one layout, `templates/base.html`.
- *Responsive at phone width*: viewport meta tag, flexible grids (`auto-fill`/`minmax`), a `@media (max-width: 600px)` block, tables scroll inside their box. Checked at 375 px: no sideways scrolling.
- *Accessible forms*: every input has a `<label for>`; radio/checkbox groups use `<fieldset>/<legend>`; each error message is linked with `aria-describedby`, the field gets `aria-invalid`, and the first wrong field gets focus (`autofocus`). The form pieces are in `templates/_fields.html`.

**Client side**
- *Dynamic DOM*: `static/js/home.js` asks the server for the games (`/api/games`) and builds the cards with `createElement`. Genre buttons, the search box and "describe what you want" change the list without reloading.
- *Errors handled gracefully*: if the games cannot be loaded, or nothing matches, the page shows a friendly message (no blank screen). Server errors show a normal page ("We could not find that page"), never a stack trace.

**Back end: Flask.** `app.py` holds the routes. Pages are made with Jinja templates (`render_template`).

**Authentication and authorization**
- *Login*: `/register`, `/login`, `/logout`. Passwords are hashed (`generate_password_hash`); the login is kept in Flask's signed `session` cookie (`HttpOnly`, `SameSite=Lax`).
- *Protected routes*: the decorators `@login_required` and `@role_required("developer")` in `app.py`. Not logged in: redirect to the login page. Wrong role: 403 page.
- *Per-user checks*: a developer can only edit or delete their own games; only the buyer is shown the access code they received (not other players, not even the developer), and only buyers can review a game; only the author can delete a community post.

**Data: JSON files, validated on the server.** `storage.py` reads and writes `data/*.json`. `validation.py` checks every form (length, type, allowed genres, price range, rating 1-5, that the store link is a real `http://` or `https://` address, that every access code has a valid shape and is never repeated...). The browser is never trusted.

**Quality**
- *No secrets in the source*: `SECRET_KEY` and `SEED_PASSWORD` come from environment variables or `.env` (`config.py`). `.env` is in `.gitignore`.
- *No debug mode in the run configuration*: `app.run(debug=False)`.
- *Does not crash on bad input*: bad forms give error messages, unknown or non-numeric ids give a 404 page, oversized requests give a 413 page, a damaged or missing data file is treated as empty (the damaged one is kept as `*.bad`), and a catch-all handler shows a friendly 500 page. The tests try all of these.

## Files

| File | What it does |
|---|---|
| `app.py` | The Flask app: all routes, login decorators, error pages |
| `config.py` | Reads settings and secrets from the environment; fixed lists (genres, roles, commission) |
| `storage.py` | Reads and writes the JSON files safely (write to a temp file, then swap) |
| `validation.py` | Server-side checks for registration, games, feedback and posts |
| `suggest.py` | "Describe what you want": finds genres from keywords |
| `templates/` | Jinja pages: `base.html` (shared layout), `_fields.html` (form pieces), one file per page |
| `static/css/style.css` | Styles and the colour palette from the LofiCade prototype |
| `static/js/home.js` | The only JavaScript: filtering and drawing the game list |
| `data/` | The JSON files (created when you seed or register; not committed) |

## How the main flows work

**Register**: browser POSTs the form to `/register` -> `validate_register` checks it -> if there are errors, the same page is shown again with messages and the typed values (status 400) -> otherwise the user is saved with a hashed password, `session["user_id"]` is set, and they are redirected (developer to the dashboard, player to the library).

**Protected page**: `@login_required` runs before the view. It asks `current_user()` (looks up `session["user_id"]` in `users.json`). `None` means redirect to login. `@role_required("developer")` also compares the role and answers 403 if it does not match.

**Buying**: POST `/game/<id>/buy` -> checks (not your own game, not already owned, codes still in stock) -> takes the next unused code out of the game's stock -> saves a purchase with that code, the price, the 20% fee and the developer's earnings (all in cents) -> the dashboard adds up the earnings. The code is removed from the stock first, so it can never be sold twice; if something fails in between, a code might be lost, but it cannot be given to two people.

**Access codes (no file storage)**: the site does not host game files. A developer who sells on a store such as Steam can generate keys for their game and paste them into the "access codes" box (one per line), together with the link to their store page. Each code is sold once: a buyer gets one code and is sent to the store page to redeem it there. `parse_codes` in `validation.py` checks each code (letters, numbers and dashes, 4 to 40 characters), rejects repeats (also against codes already sold) and limits a game to 1000 codes. When the stock is empty the game shows "Sold out". The code is only put into the page for the person who bought it, and the store link opens in a new tab with `rel="noopener noreferrer"`; the link itself must start with `http://` or `https://`.

**Home page list**: `home.js` calls `fetch('/api/games')`, Flask answers with JSON (`jsonify`), and the script draws a card for each game.
