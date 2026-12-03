"""'Describe what you want' search.

Turns a sentence into genres by looking for keywords. It is a simple rule-based
matcher (no outside service, no API key). The database does the real filtering.
"""
import config

KEYWORDS = {
    "Cozy": ["cozy", "cosy", "warm", "comfy", "gentle", "cottage", "wholesome"],
    "Chill": ["calm", "relax", "chill", "peaceful", "unwind", "quiet", "sleepy"],
    "Puzzle": ["puzzle", "brain", "think", "solve", "logic", "maze"],
    "Adventure": ["adventure", "explore", "journey", "story", "quest"],
    "RPG": ["rpg", "role", "level up", "fantasy", "character"],
    "Pixel Art": ["pixel", "retro", "8-bit", "old school"],
}


def suggest_genres(sentence):
    """Returns the list of genres whose keywords appear in the sentence."""
    sentence = str(sentence).lower()
    found = []
    for genre in config.GENRES:
        for word in KEYWORDS.get(genre, []):
            if word in sentence:
                found.append(genre)
                break
    return found
