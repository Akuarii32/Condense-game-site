"""Reads and writes the JSON data files (users, games, purchases, reviews, posts).

Each file holds a list of records. Money is stored in cents (whole numbers).
"""
import json
import os
import tempfile

import config

DATA_DIR = config.DATA_DIR   # tests change this to a temporary folder


def _path(name):
    return os.path.join(DATA_DIR, name + ".json")


def read_all(name):
    """Returns the list stored in <name>.json.
    A missing, empty or damaged file gives an empty list instead of crashing."""
    try:
        with open(_path(name), encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError):
        # Damaged file: keep a copy to look at later, then start fresh.
        try:
            os.replace(_path(name), _path(name) + ".bad")
        except OSError:
            pass
        return []
    if not isinstance(data, list):
        return []
    return data


def write_all(name, records):
    """Saves the list. It writes to a temporary file first and then swaps it in,
    so a crash in the middle can never leave a half-written file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    os.replace(temp_path, _path(name))


def next_id(records):
    """The next free id number (1 for an empty list)."""
    biggest = 0
    for record in records:
        if record["id"] > biggest:
            biggest = record["id"]
    return biggest + 1


def find(records, record_id):
    """Returns the record with this id, or None."""
    for record in records:
        if record["id"] == record_id:
            return record
    return None
