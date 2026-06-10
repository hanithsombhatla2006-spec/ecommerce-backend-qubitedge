"""
user.py
-------
Handles customer registration, login, and profile utilities.
Admin login is handled here as well (same users table, role = 'admin').
"""

import sqlite3
from database import get_connection


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _validate_email(email: str) -> bool:
    """Very basic e-mail format check (must contain '@' and '.')."""
    return "@" in email and "." in email.split("@")[-1]


def _email_exists(cursor: sqlite3.Cursor, email: str) -> bool:
    """Return True if the e-mail is already registered."""
    cursor.execute("SELECT 1 FROM users WHERE email = ?", (email,))
    return cursor.fetchone() is not None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def register_user() -> None:
    """
    Prompt for name, e-mail, and password, then insert a new customer
    into the users table.
    """
    print("\n" + "=" * 45)
    print("          CUSTOMER REGISTRATION")
    print("=" * 45)

    name = input("  Enter your full name   : ").strip()
    if not name:
        print("  [!] Name cannot be empty.")
        return

    email = input("  Enter your e-mail      : ").strip().lower()
    if not _validate_email(email):
        print("  [!] Invalid e-mail format.")
        return

    password = input("  Enter a password       : ").strip()
    if not password:
        print("  [!] Password cannot be empty.")
        return

    confirm = input("  Confirm your password  : ").strip()
    if password != confirm:
        print("  [!] Passwords do not match.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        if _email_exists(cursor, email):
            print("  [!] This e-mail is already registered. Please login.")
            return

        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (name, email, password, "customer"),
        )
        conn.commit()
        print("\n  [OK] Registration successful! You can now login.")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def login_user() -> dict | None:
    """
    Authenticate a customer (role = 'customer').
    Returns the user row as a dict on success, or None on failure.
    """
    print("\n" + "=" * 45)
    print("             CUSTOMER LOGIN")
    print("=" * 45)

    email = input("  E-mail   : ").strip().lower()
    password = input("  Password : ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND password = ? AND role = 'customer'",
            (email, password),
        )
        row = cursor.fetchone()
        if row:
            user = dict(row)
            print(f"\n  [OK] Welcome back, {user['name']}!")
            return user
        else:
            print("  [!] Invalid e-mail or password.")
            return None
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
        return None
    finally:
        conn.close()


def login_admin() -> dict | None:
    """
    Authenticate an admin (role = 'admin').
    Returns the user row as a dict on success, or None on failure.
    """
    print("\n" + "=" * 45)
    print("              ADMIN LOGIN")
    print("=" * 45)

    email = input("  Admin E-mail   : ").strip().lower()
    password = input("  Admin Password : ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND password = ? AND role = 'admin'",
            (email, password),
        )
        row = cursor.fetchone()
        if row:
            admin = dict(row)
            print(f"\n  [OK] Welcome, {admin['name']}!")
            return admin
        else:
            print("  [!] Invalid admin credentials.")
            return None
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
        return None
    finally:
        conn.close()
