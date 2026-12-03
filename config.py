"""Settings for the app.

Secrets (like SECRET_KEY) are read from environment variables, or from a local
.env file. They are never written in the source code.
"""
import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_env_file(path):
    """Reads lines like NAME=value from a .env file into the environment.
    A variable that is already set in the real environment is not overwritten."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


load_env_file(os.path.join(BASE_DIR, ".env"))

SECRET_KEY = os.environ.get("SECRET_KEY")
SECRET_KEY_IS_TEMPORARY = not SECRET_KEY
if SECRET_KEY_IS_TEMPORARY:
    # No key set: make a temporary random one so the site still runs.
    # (Everyone is logged out whenever the server restarts.)
    SECRET_KEY = secrets.token_hex(32)

DATA_DIR = os.environ.get("DATA_DIR", os.path.join(BASE_DIR, "data"))

try:
    PORT = int(os.environ.get("PORT", "5000"))
except ValueError:
    PORT = 5000

#Fixed lists used for validation and for the forms
ROLES = ["player", "developer"]
GENRES = ["Cozy", "RPG", "Pixel Art", "Adventure", "Chill", "Puzzle"]
COVERS = ["cover-1", "cover-2", "cover-3", "cover-4", "cover-5", "cover-6"]
DIFFICULTY = ["Too easy", "Just right", "Too hard"]
COMMISSION_RATE = 0.20   # the platform keeps 20% of every sale
