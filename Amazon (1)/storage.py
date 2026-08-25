"""
storage.py
Generic helper functions for reading and writing JSON files.
All persistence (users, products, carts, orders) goes through here so
there is a single place that handles missing files / corrupt data.
"""

import json
import os


def load_json(filepath, default):
    """
    Load JSON data from filepath.
    If the file does not exist, it is created with `default` as its content.
    If the file exists but is corrupt/unreadable, `default` is returned
    (the program will not crash, but the bad file is left untouched).
    """
    if not os.path.exists(filepath):
        _ensure_directory(filepath)
        save_json(filepath, default)
        return default

    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        print(f"[Warning] Could not read {filepath}, using empty data instead.")
        return default


def save_json(filepath, data):
    """Write `data` to filepath as pretty-printed JSON."""
    _ensure_directory(filepath)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def _ensure_directory(filepath):
    directory = os.path.dirname(filepath)
    if directory:
        os.makedirs(directory, exist_ok=True)
