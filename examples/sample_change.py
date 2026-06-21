"""Deliberately flawed sample used to demonstrate the code-review skill.

Run the triage pass against it:
    python scripts/analyze_diff.py examples/sample_change.py

Then see examples/sample_review.md for the full review this produces.
"""
import sqlite3

API_KEY = "sk_live_8f3kd92ldfjsl29fjsldkfj"  # demo secret, not real


def get_user(db_path, user_id):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    # Vulnerable: user_id concatenated straight into SQL.
    cur.execute("SELECT * FROM users WHERE id = " + str(user_id))
    return cur.fetchone()


def average(numbers=[]):
    # Mutable default arg + no empty-list guard.
    total = 0
    for n in numbers:
        total += n
    return total / len(numbers)


def find_first(items, target):
    # O(n^2) when called in a loop; also returns None implicitly on no-match.
    for i in range(len(items)):
        if items.index(target) == i:
            return i


def load_config(raw):
    import yaml
    # Unsafe: full loader on untrusted input.
    return yaml.load(raw)
