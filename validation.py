"""Server-side validation. The browser's checks can be bypassed, so the server
checks everything again.

Each function returns (clean, errors):
  clean  = the cleaned-up values
  errors = a dictionary {field name: message}. Empty means everything is valid.
"""
import re
from urllib.parse import urlparse

import config

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CODE_PATTERN = re.compile(r"^[A-Za-z0-9-]{4,40}$")   # letters, numbers and dashes, like XXXXX-XXXXX-XXXXX
MAX_CODES = 1000                                        # most codes one game can have


def text(form, name):
    """Gets a form value as stripped text. A missing field becomes ''."""
    return str(form.get(name, "")).strip()


def validate_register(form, users):
    errors = {}
    name = text(form, "name")
    email = text(form, "email").lower()
    password = form.get("password", "")
    confirm = form.get("confirm", "")
    role = text(form, "role")

    if len(name) < 2 or len(name) > 40:
        errors["name"] = "Display name must be 2 to 40 characters."
    if len(email) > 120 or not EMAIL_PATTERN.match(email):
        errors["email"] = "Enter a valid email address."
    else:
        for user in users:
            if user["email"] == email:
                errors["email"] = "An account with this email already exists."
    if len(password) < 8 or len(password) > 100:
        errors["password"] = "Password must be 8 to 100 characters."
    elif not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        errors["password"] = "Password must contain at least one letter and one number."
    if confirm != password:
        errors["confirm"] = "The two passwords do not match."
    if role not in config.ROLES:
        errors["role"] = "Choose player or developer."

    clean = {"name": name, "email": email, "role": role}
    return clean, errors


def is_web_link(url):
    """True for a full web address such as https://store.steampowered.com/app/123.
    Only http and https are accepted: a "link" like javascript:alert(1) would run code when clicked."""
    if len(url) > 300 or re.search(r"\s", url):
        return False
    try:
        parts = urlparse(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and parts.netloc != ""


def parse_codes(code_text, existing_codes, required):
    """Turns the "one code per line" text box into a list of codes.
    existing_codes = codes the game already has (unsold or sold): a code may never be used twice.
    Returns (codes, error message). The message is '' when everything is fine."""
    codes = []
    for line in code_text.splitlines():
        code = line.strip()
        if code == "":
            continue                                        # ignore blank lines
        if not CODE_PATTERN.match(code):
            return [], "Codes can only use letters, numbers and dashes (4 to 40 characters each)."
        if code in codes or code in existing_codes:
            return [], "Every code must be different. This one is repeated: " + code
        codes.append(code)
    if required and len(codes) == 0:
        return [], "Add at least one access code."
    if len(existing_codes) + len(codes) > MAX_CODES:
        return [], "A game can have at most %d codes." % MAX_CODES
    return codes, ""


def validate_game(form, existing_codes=(), require_codes=True):
    errors = {}
    title = text(form, "title")
    tagline = text(form, "tagline")
    description = text(form, "description")
    redeem_url = text(form, "redeem_url")
    code_text = str(form.get("codes", ""))
    price_text = text(form, "price")
    genres = form.getlist("genres")
    cover = text(form, "cover")

    if len(title) < 2 or len(title) > 60:
        errors["title"] = "Title must be 2 to 60 characters."
    if len(tagline) < 5 or len(tagline) > 100:
        errors["tagline"] = "Tagline must be 5 to 100 characters."
    if len(description) < 20 or len(description) > 1000:
        errors["description"] = "Description must be 20 to 1000 characters."

    if not is_web_link(redeem_url):
        errors["redeem_url"] = "Enter a full link starting with http:// or https:// (up to 300 characters)."

    new_codes, code_error = parse_codes(code_text, existing_codes, require_codes)
    if code_error:
        errors["codes"] = code_error

    price_cents = 0
    try:
        price = float(price_text)
    except ValueError:
        errors["price"] = "Enter a price like 9.99 (use 0 for free)."
    else:
        if not (0 <= price <= 100):   # also rejects "nan" and "inf"
            errors["price"] = "Price must be between 0 and 100."
        else:
            price_cents = round(price * 100)

    valid_genres = []
    for genre in genres:
        if genre in config.GENRES and genre not in valid_genres:
            valid_genres.append(genre)
    if len(valid_genres) != len(genres) or len(valid_genres) < 1 or len(valid_genres) > 3:
        errors["genres"] = "Choose 1 to 3 genres."
    if cover not in config.COVERS:
        errors["cover"] = "Choose a cover colour."

    clean = {"title": title, "tagline": tagline, "description": description,
             "redeem_url": redeem_url, "new_codes": new_codes, "price_cents": price_cents, "genres": valid_genres, "cover": cover}
    return clean, errors


def validate_review(form):
    errors = {}
    rating_text = text(form, "rating")
    difficulty = text(form, "difficulty")
    recommend = text(form, "recommend")
    comment = text(form, "comment")

    rating = 0
    if rating_text in ["1", "2", "3", "4", "5"]:
        rating = int(rating_text)
    else:
        errors["rating"] = "Choose a rating from 1 to 5."
    if difficulty not in config.DIFFICULTY:
        errors["difficulty"] = "Choose how difficult the game was."
    if recommend not in ["Yes", "No"]:
        errors["recommend"] = "Choose yes or no."
    if len(comment) > 300:
        errors["comment"] = "Keep the comment under 300 characters (it is optional)."

    clean = {"rating": rating, "difficulty": difficulty, "recommend": recommend, "comment": comment}
    return clean, errors


def validate_post(form):
    errors = {}
    title = text(form, "title")
    body = text(form, "body")
    if len(title) < 3 or len(title) > 80:
        errors["title"] = "Title must be 3 to 80 characters."
    if len(body) < 5 or len(body) > 1000:
        errors["body"] = "Message must be 5 to 1000 characters."
    return {"title": title, "body": body}, errors
