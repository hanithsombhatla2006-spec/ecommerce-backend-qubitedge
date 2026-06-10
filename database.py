"""
database.py
-----------
Handles SQLite database connection, schema creation, and seeding.
All other modules import `get_connection()` from here.
"""

import sqlite3
import os

# Path to the SQLite database file (same directory as this script)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecommerce.db")


def get_connection() -> sqlite3.Connection:
    """
    Return a new SQLite connection with foreign key support enabled.
    Row factory is set so rows behave like dictionaries.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # access columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # enforce FK constraints
    return conn


def initialize_database() -> None:
    """
    Create all tables if they do not already exist and seed the default
    admin account.  Safe to call every time the app starts.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ------------------------------------------------------------------
    # DDL: Create tables
    # ------------------------------------------------------------------
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            email     TEXT    NOT NULL UNIQUE,
            password  TEXT    NOT NULL,
            role      TEXT    NOT NULL DEFAULT 'customer'
        );

        CREATE TABLE IF NOT EXISTS products (
            product_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name   TEXT    NOT NULL,
            category       TEXT    NOT NULL,
            price          REAL    NOT NULL CHECK(price >= 0),
            stock_quantity INTEGER NOT NULL CHECK(stock_quantity >= 0)
        );

        CREATE TABLE IF NOT EXISTS cart (
            cart_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER NOT NULL CHECK(quantity > 0),
            FOREIGN KEY (user_id)    REFERENCES users(user_id)    ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
            UNIQUE (user_id, product_id)   -- one row per product per user
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER NOT NULL,
            order_date   TEXT    NOT NULL,
            total_amount REAL    NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id      INTEGER NOT NULL,
            product_id    INTEGER NOT NULL,
            quantity      INTEGER NOT NULL,
            price         REAL    NOT NULL,
            FOREIGN KEY (order_id)    REFERENCES orders(order_id)     ON DELETE CASCADE,
            FOREIGN KEY (product_id)  REFERENCES products(product_id) ON DELETE SET NULL
        );
    """)

    # ------------------------------------------------------------------
    # Seed: Hardcoded admin account (insert only if not present)
    # ------------------------------------------------------------------
    cursor.execute("SELECT 1 FROM users WHERE email = ?", ("admin@shop.com",))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            ("Administrator", "admin@shop.com", "admin123", "admin"),
        )

    conn.commit()
    conn.close()
