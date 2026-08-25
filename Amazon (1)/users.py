"""
users.py
Handles user registration, login and persistence to users.json.
Passwords are never stored in plain text: each user gets a random salt,
and we store sha256(salt + password) (bonus: password hashing).

Bonus: admin mode. Users can carry an "is_admin" flag; admins get extra
menu options in main.py (add / update products). On first run, when
users.json doesn't exist yet, a default admin account is seeded so there's
always a way into admin mode:
    username: admin
    password: admin123
"""

import hashlib
import secrets
import os

from storage import load_json, save_json

USERS_FILE = "data/users.json"
MIN_PASSWORD_LENGTH = 6

DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"


class UserManager:
    def __init__(self, filepath=USERS_FILE):
        self.filepath = filepath
        file_existed = os.path.exists(self.filepath)
        self.users = load_json(self.filepath, [])

        if not file_existed:
            # First run: seed a default admin account so admin mode is reachable.
            self._create_user(DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD, is_admin=True)

    # ---------- internal helpers ----------

    @staticmethod
    def _hash_password(password, salt):
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

    def _find_user(self, username):
        for user in self.users:
            if user["username"].lower() == username.lower():
                return user
        return None

    def _save(self):
        save_json(self.filepath, self.users)

    def _create_user(self, username, password, is_admin=False):
        salt = secrets.token_hex(8)
        password_hash = self._hash_password(password, salt)
        self.users.append({
            "username": username,
            "salt": salt,
            "password_hash": password_hash,
            "is_admin": is_admin,
        })
        self._save()

    # ---------- public API ----------

    def username_exists(self, username):
        return self._find_user(username) is not None

    def register(self, username, password):
        username = (username or "").strip()
        password = password or ""

        if not username:
            return False, "Username cannot be empty."
        if self.username_exists(username):
            return False, "That username is already taken."
        if len(password) < MIN_PASSWORD_LENGTH:
            return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters."

        self._create_user(username, password, is_admin=False)
        return True, "Registration successful! You can now log in."

    def login(self, username, password):
        user = self._find_user(username or "")
        if user is None:
            return False, "No account found with that username."

        if self._hash_password(password or "", user["salt"]) != user["password_hash"]:
            return False, "Incorrect password."

        return True, f"Welcome back, {user['username']}!"

    def is_admin(self, username):
        user = self._find_user(username or "")
        return bool(user and user.get("is_admin", False))
