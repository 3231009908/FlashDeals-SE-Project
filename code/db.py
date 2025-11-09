"""SQLite database initialization and connection helpers.

This module defines functions to initialize and access the SQLite database
for the '瞬时优品' C2C platform prototype.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional

from .config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """Create a new SQLite connection with row factory set to dict-like rows.

    Returns:
        sqlite3.Connection: A connection object with `row_factory` configured.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _exec(conn: sqlite3.Connection, sql: str, params: Optional[Iterable] = None) -> None:
    """Execute a single SQL statement safely.

    Args:
        conn: The SQLite connection.
        sql: The SQL string to execute.
        params: Optional parameters for the SQL statement.
    """
    conn.execute(sql, params or [])


def init_db() -> None:
    """Initialize the database schema if it does not already exist.

    This creates tables for users, products, product trade info, categories,
    favorites, and messages. Idempotent and safe to call multiple times.
    """
    # Ensure directory exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    try:
        # Users table
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                avatar_url TEXT,
                nickname TEXT,
                created_at TEXT NOT NULL
            );
            """,
        )

        # Categories table
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            );
            """,
        )

        # Products table (static info)
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                category_id INTEGER,
                image_url TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );
            """,
        )

        # ProductTradeInfo table (dynamic trading info)
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS product_trade_info (
                product_id INTEGER PRIMARY KEY,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                status TEXT NOT NULL, -- 'pending_review', 'on_sale', 'sold', 'archived'
                updated_at TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """,
        )

        # Favorites relation (many-to-many User <-> Product)
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS favorites (
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, product_id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """,
        )

        # Messages table (lightweight messaging center)
        _exec(
            conn,
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                buyer_id INTEGER NOT NULL,
                seller_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                role TEXT NOT NULL, -- 'buyer' or 'seller'
                content TEXT NOT NULL,
                read INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (buyer_id) REFERENCES users(id),
                FOREIGN KEY (seller_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """,
        )

        conn.commit()
    finally:
        conn.close()


def seed_categories(names: Iterable[str]) -> None:
    """Seed the categories table with provided names if not already present.

    Args:
        names: Iterable of category names to ensure exist in the database.
    """
    conn = get_connection()
    try:
        for name in names:
            conn.execute(
                "INSERT OR IGNORE INTO categories (name) VALUES (?)",
                (name,),
            )
        conn.commit()
    finally:
        conn.close()

