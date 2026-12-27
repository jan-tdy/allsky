#!/usr/bin/env python3
"""Manage API users, e.g., a read-only user for Home Assistant.

Usage: api_user.py [--json] [--managed-only] add USER [--full] | passwd USER | delete USER | list

Passwords are generated and shown once.  Run it as the Allsky user:
    ${ALLSKY_HOME}/venv/bin/python ${ALLSKY_HOME}/server/api_user.py add homeassistant

--managed-only (used by the WebUI) only allows read-only users to be added,
changed or deleted; all other users are listed but never touched.
"""
import argparse
import json
import os
import re
import secrets
import sqlite3
import sys
from pathlib import Path

home = os.environ.get("ALLSKY_HOME") or str(Path(__file__).resolve().parent.parent)
os.environ["ALLSKY_HOME"] = home
variables = Path(home) / "variables.json"
if variables.is_file():
    for key, value in json.loads(variables.read_text(encoding="utf-8")).items():
        os.environ.setdefault(key, "" if value is None else str(value))

import bcrypt
from modules.auth_utils import (
    DEFAULT_AUTH_USERNAME, get_db_path, get_full_permissions, init_auth_db, load_env_credentials,
)

READ_ONLY = {"allsky": ["read"]}
USERNAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,31}")


class UserError(Exception):
    pass


def access_of(perms):
    if perms == READ_ONLY:
        return "read-only"
    return "full" if perms == get_full_permissions() else "custom"


def new_password_hash():
    password = secrets.token_urlsafe(24)
    return password, bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def run(args, conn):
    if args.command == "list":
        users = []
        for name, raw in conn.execute("SELECT username, permissions FROM users ORDER BY username"):
            perms = json.loads(raw)
            users.append({"username": name, "access": access_of(perms), "managed": perms == READ_ONLY})
        return {"users": users}

    if not args.user or not USERNAME.fullmatch(args.user):
        raise UserError("User name must be 1-32 letters, digits, '.', '_' or '-', starting with a letter or digit.")
    row = conn.execute("SELECT permissions FROM users WHERE username = ?", (args.user,)).fetchone()
    if args.managed_only and args.full:
        raise UserError("Only read-only users can be added here.")

    if args.command == "add":
        if row:
            raise UserError(f"User '{args.user}' already exists.")
        reserved = {DEFAULT_AUTH_USERNAME.lower(), str(load_env_credentials()[0]).lower()}
        if args.user.lower() in reserved:
            raise UserError(f"'{args.user}' is reserved; use another name.")
        password, hashed = new_password_hash()
        perms = get_full_permissions() if args.full else READ_ONLY
        conn.execute("INSERT INTO users (username, password, permissions) VALUES (?, ?, ?)",
                     (args.user, hashed, json.dumps(perms)))
        return {"username": args.user, "password": password}

    if not row:
        raise UserError(f"No user '{args.user}'.")
    if args.user == DEFAULT_AUTH_USERNAME and args.command == "delete":
        raise UserError(f"'{args.user}' is the built-in user.")
    if args.managed_only and json.loads(row[0]) != READ_ONLY:
        raise UserError(f"'{args.user}' is not a read-only user and cannot be changed here.")

    if args.command == "delete":
        conn.execute("DELETE FROM users WHERE username = ?", (args.user,))
        return {"deleted": args.user}
    password, hashed = new_password_hash()
    conn.execute("UPDATE users SET password = ? WHERE username = ?", (hashed, args.user))
    return {"username": args.user, "password": password}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--managed-only", action="store_true", help="only read-only users can be changed")
    parser.add_argument("command", choices=["add", "passwd", "delete", "list"])
    parser.add_argument("user", nargs="?")
    parser.add_argument("--full", action="store_true", help="with 'add': allow everything, not just reading")
    args = parser.parse_args()

    try:
        init_auth_db()
        conn = sqlite3.connect(get_db_path(), timeout=10)
        try:
            result = run(args, conn)
            conn.commit()
        finally:
            conn.close()
    except UserError as err:
        print(json.dumps({"error": str(err)}) if args.json else err)
        return 1
    except (sqlite3.Error, OSError, ValueError):
        print(json.dumps({"error": "Could not use the user database."}) if args.json else "Could not use the user database.")
        return 1

    if args.json:
        print(json.dumps(result))
    elif "users" in result:
        for user in result["users"]:
            print(f"{user['username']}\t{user['access']}")
    elif "deleted" in result:
        print(f"Deleted '{result['deleted']}'.")
    else:
        print(f"User: {result['username']}\nPassword: {result['password']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
