from datetime import date
from functools import wraps

from flask import (Flask, abort, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

import config
import storage
import validation
from suggest import suggest_genres

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY             # signs the login cookie
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024              # reject huge requests (413)
app.config["SESSION_COOKIE_HTTPONLY"] = True              # JavaScript cannot read the cookie
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"             # not sent on cross-site form posts


# Helpers

def current_user():
    """The logged-in user (a dictionary) or None. Looked up once per request."""
    if "user" not in g:
        g.user = None
        user_id = session.get("user_id")
        if isinstance(user_id, int):
            g.user = storage.find(storage.read_all("users"), user_id)
    return g.user


@app.context_processor
def add_to_templates():
    """Variables every template can use."""
    cover_options = []
    for cover in config.COVERS:
        cover_options.append((cover, "Style " + cover[-1]))
    return {"current_user": current_user(), "genres": config.GENRES, "cover_options": cover_options}


@app.template_filter("money")
def money(cents):
    return "$%.2f" % (cents / 100)


@app.template_filter("price")
def price(cents):
    if cents == 0:
        return "Free"
    return money(cents)


def login_required(view):
    """AUTHENTICATION: the visitor must be logged in."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            flash("Please log in to see that page.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def role_required(role):
    """AUTHORIZATION: the visitor must be logged in AND have this role."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = current_user()
            if user is None:
                flash("Please log in to see that page.")
                return redirect(url_for("login"))
            if user["role"] != role:
                abort(403)                                  # logged in, but the wrong kind of account
            return view(*args, **kwargs)
        return wrapper
    return decorator


def get_game_or_404(game_id):
    game = storage.find(storage.read_all("games"), game_id)
    if game is None:
        abort(404)
    return game


def find_purchase(user_id, game_id):
    """The purchase record of this user for this game, or None."""
    for purchase in storage.read_all("purchases"):
        if purchase["user_id"] == user_id and purchase["game_id"] == game_id:
            return purchase
    return None


def has_purchased(user_id, game_id):
    return find_purchase(user_id, game_id) is not None


def average_rating(game_id, reviews):
    """Average of the ratings for one game, or None if nobody rated it yet."""
    total = 0
    count = 0
    for review in reviews:
        if review["game_id"] == game_id:
            total = total + review["rating"]
            count = count + 1
    if count == 0:
        return None
    return round(total / count, 1)


def user_name(users, user_id):
    user = storage.find(users, user_id)
    if user is None:
        return "Unknown"
    return user["name"]


def today():
    return date.today().isoformat()


def go_to_start_page(user):
    """Where to send someone right after they log in or sign up."""
    if user["role"] == "developer":
        return redirect(url_for("dashboard"))
    return redirect(url_for("library"))


# Home page and JSON data for the page's JavaScript

@app.route("/")
def home():
    featured = None
    games = storage.read_all("games")
    for game in games:
        if game.get("featured"):
            featured = game
    if featured is None and len(games) > 0:
        featured = games[0]
    return render_template("index.html", featured=featured)


@app.route("/api/games")
def api_games():
    """All games as JSON. home.js fetches this to draw the game list."""
    games = storage.read_all("games")
    users = storage.read_all("users")
    reviews = storage.read_all("reviews")
    result = []
    for game in games:
        result.append({
            "id": game["id"],
            "title": game["title"],
            "tagline": game["tagline"],
            "developer": user_name(users, game["developer_id"]),
            "price_cents": game["price_cents"],
            "genres": game["genres"],
            "cover": game["cover"],
            "in_stock": len(game.get("codes", [])) > 0,        # False = sold out
            "rating": average_rating(game["id"], reviews),
        })
    return jsonify({"games": result})


@app.route("/api/suggest")
def api_suggest():
    """'Describe what you want': a sentence in, matching genres out."""
    sentence = request.args.get("q", "")[:200]
    return jsonify({"genres": suggest_genres(sentence)})

# Accounts

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        users = storage.read_all("users")
        clean, errors = validation.validate_register(request.form, users)
        if errors:
            return render_template("register.html", errors=errors, values=clean), 400

        user = {
            "id": storage.next_id(users),
            "name": clean["name"],
            "email": clean["email"],
            "role": clean["role"],
            "password_hash": generate_password_hash(request.form["password"]),  # never store the password itself
            "created": today(),
        }
        users.append(user)
        storage.write_all("users", users)

        session.clear()
        session["user_id"] = user["id"]
        flash("Welcome to IndieMarket, " + user["name"] + "!")
        return go_to_start_page(user)
    return render_template("register.html", errors={}, values={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = validation.text(request.form, "email").lower()
        password = request.form.get("password", "")

        found = None
        for user in storage.read_all("users"):
            if user["email"] == email:
                found = user

        if found is None or not check_password_hash(found["password_hash"], password):
            # One message for both cases, so it does not reveal which emails exist.
            return render_template("login.html", form_error="Incorrect email or password.",
                                   values={"email": email}), 401

        session.clear()
        session["user_id"] = found["id"]
        flash("Welcome back, " + found["name"] + "!")
        return go_to_start_page(found)
    return render_template("login.html", form_error="", values={})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You are logged out.")
    return redirect(url_for("home"))


# Game page, buying, feedback

def difficulty_options():
    """(value, text) pairs for the difficulty radio buttons."""
    options = []
    for level in config.DIFFICULTY:
        options.append((level, level))
    return options


def show_game(game_id, errors=None, values=None, status=200):
    """Draws the game page. Used for the normal page and for a feedback form with errors."""
    game = get_game_or_404(game_id)
    users = storage.read_all("users")
    all_reviews = storage.read_all("reviews")

    reviews = []
    for review in all_reviews:
        if review["game_id"] == game_id:
            reviews.append(dict(review, author=user_name(users, review["user_id"])))

    user = current_user()
    owned = False
    reviewed = False
    my_code = ""
    if user is not None:
        purchase = find_purchase(user["id"], game_id)
        if purchase is not None:
            owned = True
            my_code = purchase.get("code", "")
        for review in reviews:
            if review["user_id"] == user["id"]:
                reviewed = True

    return render_template(
        "game.html", game=game, developer=user_name(users, game["developer_id"]),
        reviews=reviews, average=average_rating(game_id, all_reviews),
        owned=owned, reviewed=reviewed, my_code=my_code,       # the code is only put in the page for the person who bought it
        codes_left=len(game.get("codes", [])),
        is_owner=(user is not None and user["id"] == game["developer_id"]),
        errors=errors or {}, values=values or {}, difficulty_options=difficulty_options()), status


@app.route("/game/<int:game_id>")
def game_page(game_id):
    return show_game(game_id)


@app.route("/game/<int:game_id>/buy", methods=["POST"])
@login_required
def buy(game_id):
    games = storage.read_all("games")
    game = storage.find(games, game_id)
    if game is None:
        abort(404)
    user = current_user()
    codes = game.get("codes", [])                           # the unused access codes

    if game["developer_id"] == user["id"]:
        flash("You cannot buy your own game.")
    elif has_purchased(user["id"], game_id):
        flash("You already own this game.")
    elif len(codes) == 0:
        flash("Sorry, this game is sold out. The developer needs to add more codes.")
    else:
        code = codes.pop(0)                                 # take the next unused code
        storage.write_all("games", games)                   # first remove it from the stock, so it can never be sold twice
        fee = round(game["price_cents"] * config.COMMISSION_RATE)
        purchases = storage.read_all("purchases")
        purchases.append({
            "id": storage.next_id(purchases),
            "user_id": user["id"],
            "game_id": game_id,
            "code": code,                                  # this buyer's code
            "price_cents": game["price_cents"],
            "fee_cents": fee,                              # kept by the platform
            "earnings_cents": game["price_cents"] - fee,   # paid to the developer
            "date": today(),
        })
        storage.write_all("purchases", purchases)
        flash("Thank you! This is a demo: no payment was taken. Your access code is on this page.")
    return redirect(url_for("game_page", game_id=game_id))


@app.route("/game/<int:game_id>/review", methods=["POST"])
@login_required
def submit_review(game_id):
    get_game_or_404(game_id)
    user = current_user()
    if not has_purchased(user["id"], game_id):
        abort(403)                                          # only buyers may review

    reviews = storage.read_all("reviews")
    for review in reviews:
        if review["game_id"] == game_id and review["user_id"] == user["id"]:
            flash("You already left feedback for this game.")
            return redirect(url_for("game_page", game_id=game_id))

    clean, errors = validation.validate_review(request.form)
    if errors:
        return show_game(game_id, errors, clean, 400)

    clean["id"] = storage.next_id(reviews)
    clean["game_id"] = game_id
    clean["user_id"] = user["id"]
    clean["date"] = today()
    reviews.append(clean)
    storage.write_all("reviews", reviews)
    flash("Thanks for your feedback!")
    return redirect(url_for("game_page", game_id=game_id))


# Player library (login required)

@app.route("/library")
@login_required
def library():
    user = current_user()
    games = storage.read_all("games")
    owned = []
    for purchase in storage.read_all("purchases"):
        if purchase["user_id"] == user["id"]:
            game = storage.find(games, purchase["game_id"])
            if game is not None:
                owned.append({"game": game, "date": purchase["date"], "code": purchase.get("code", "")})
    return render_template("library.html", owned=owned)



# Developer dashboard (developers only)

@app.route("/dashboard")
@role_required("developer")
def dashboard():
    user = current_user()
    purchases = storage.read_all("purchases")
    reviews = storage.read_all("reviews")

    rows = []
    total_earnings = 0
    for game in storage.read_all("games"):
        if game["developer_id"] != user["id"]:
            continue                                        # only my own games
        sales = 0
        earnings = 0
        for purchase in purchases:
            if purchase["game_id"] == game["id"]:
                sales = sales + 1
                earnings = earnings + purchase["earnings_cents"]
        total_earnings = total_earnings + earnings
        rows.append({"game": game, "sales": sales, "earnings": earnings,
                     "codes_left": len(game.get("codes", [])),
                     "rating": average_rating(game["id"], reviews)})
    return render_template("dashboard.html", rows=rows, total_earnings=total_earnings,
                           commission=int(config.COMMISSION_RATE * 100))


def game_form_values(form):
    """The submitted values, kept so the form can be shown again after an error."""
    return {"title": validation.text(form, "title"), "tagline": validation.text(form, "tagline"),
            "description": validation.text(form, "description"), "redeem_url": validation.text(form, "redeem_url"),
            "codes": str(form.get("codes", "")), "price": validation.text(form, "price"),
            "genres": form.getlist("genres"), "cover": validation.text(form, "cover")}


@app.route("/dashboard/new", methods=["GET", "POST"])
@role_required("developer")
def new_game():
    if request.method == "POST":
        clean, errors = validation.validate_game(request.form, existing_codes=[], require_codes=True)
        if errors:
            return render_template("game_form.html", game=None, codes_left=0, errors=errors,
                                   values=game_form_values(request.form)), 400
        games = storage.read_all("games")
        clean["id"] = storage.next_id(games)
        clean["codes"] = clean.pop("new_codes")             # the unused codes
        clean["developer_id"] = current_user()["id"]
        clean["featured"] = False
        clean["created"] = today()
        games.append(clean)
        storage.write_all("games", games)
        flash("Game published!")
        return redirect(url_for("game_page", game_id=clean["id"]))
    return render_template("game_form.html", game=None, codes_left=0, errors={}, values={"price": "0", "genres": []})


@app.route("/dashboard/<int:game_id>/edit", methods=["GET", "POST"])
@role_required("developer")
def edit_game(game_id):
    games = storage.read_all("games")
    game = storage.find(games, game_id)
    if game is None:
        abort(404)
    if game["developer_id"] != current_user()["id"]:
        abort(403)                                          # you can only edit your own games
    codes_left = len(game.get("codes", []))

    if request.method == "POST":
        # A code must never be reused, so check against unused AND already sold codes.
        used_codes = list(game.get("codes", []))
        for purchase in storage.read_all("purchases"):
            if purchase["game_id"] == game_id:
                used_codes.append(purchase.get("code", ""))
        clean, errors = validation.validate_game(request.form, existing_codes=used_codes, require_codes=False)
        if errors:
            return render_template("game_form.html", game=game, codes_left=codes_left, errors=errors,
                                   values=game_form_values(request.form)), 400
        new_codes = clean.pop("new_codes")
        game.update(clean)
        game["codes"] = game.get("codes", []) + new_codes   # the new codes are added to the stock
        storage.write_all("games", games)
        flash("Game updated.")
        return redirect(url_for("game_page", game_id=game_id))

    values = dict(game, price="%.2f" % (game["price_cents"] / 100), codes="")
    return render_template("game_form.html", game=game, codes_left=codes_left, errors={}, values=values)


@app.route("/dashboard/<int:game_id>/delete", methods=["POST"])
@role_required("developer")
def delete_game(game_id):
    games = storage.read_all("games")
    game = storage.find(games, game_id)
    if game is None:
        abort(404)
    if game["developer_id"] != current_user()["id"]:
        abort(403)

    # Remove the game and everything that belongs to it.
    remaining_games = [other for other in games if other["id"] != game_id]
    storage.write_all("games", remaining_games)
    for name in ["purchases", "reviews"]:
        records = storage.read_all(name)
        remaining = [record for record in records if record["game_id"] != game_id]
        storage.write_all(name, remaining)
    flash("Game deleted.")
    return redirect(url_for("dashboard"))


# Community board

def show_community(errors=None, values=None, status=200):
    users = storage.read_all("users")
    posts = []
    for post in reversed(storage.read_all("posts")):        # newest first
        posts.append(dict(post, author=user_name(users, post["user_id"])))
    return render_template("community.html", posts=posts, errors=errors or {}, values=values or {}), status


@app.route("/community")
def community():
    return show_community()


@app.route("/community/new", methods=["POST"])
@login_required
def new_post():
    clean, errors = validation.validate_post(request.form)
    if errors:
        return show_community(errors, clean, 400)
    posts = storage.read_all("posts")
    clean["id"] = storage.next_id(posts)
    clean["user_id"] = current_user()["id"]
    clean["date"] = today()
    posts.append(clean)
    storage.write_all("posts", posts)
    flash("Post added.")
    return redirect(url_for("community"))


@app.route("/community/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    posts = storage.read_all("posts")
    post = storage.find(posts, post_id)
    if post is None:
        abort(404)
    if post["user_id"] != current_user()["id"]:
        abort(403)                                          # only the author can delete a post
    storage.write_all("posts", [p for p in posts if p["id"] != post_id])
    flash("Post deleted.")
    return redirect(url_for("community"))


# Error pages (the site never shows a stack trace)

ERROR_MESSAGES = {
    403: "You do not have permission to see this page.",
    404: "We could not find that page.",
    405: "That action is not allowed here.",
    413: "That request was too large.",
}


@app.errorhandler(HTTPException)
def http_error(error):
    message = ERROR_MESSAGES.get(error.code, "Something went wrong.")
    return render_template("error.html", code=error.code, message=message), error.code


@app.errorhandler(Exception)
def unexpected_error(error):
    app.logger.exception("Unexpected error")                # details go to the server log only
    return render_template("error.html", code=500,
                           message="Something went wrong on our side. Please try again."), 500


if __name__ == "__main__":
    if config.SECRET_KEY_IS_TEMPORARY:
        print("WARNING: SECRET_KEY is not set, so a temporary one is used. See README.md.")
    # debug is never turned on here
    app.run(port=config.PORT, debug=False)
