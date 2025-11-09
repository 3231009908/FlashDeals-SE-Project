"""User repository for CRUD operations against the database."""

from __future__ import annotations

import sqlite3
from typing import Optional

from ..db import get_connection
from ..models.user import User


class UserRepository:
    """Encapsulates data access for User entities."""

    def create_user(
        self, username: str, password_hash: str, phone: str, avatar_url: Optional[str], nickname: Optional[str], created_at: str
    ) -> int:
        conn = get_connection()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, phone, avatar_url, nickname, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (username, password_hash, phone, avatar_url, nickname, created_at),
            )
            conn.commit()
            return int(cur.lastrowid)
        finally:
            conn.close()

    def get_by_username(self, username: str) -> Optional[User]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cur.fetchone()
            return User(**dict(row)) if row else None
        finally:
            conn.close()

    def get_by_phone(self, phone: str) -> Optional[User]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM users WHERE phone = ?", (phone,))
            row = cur.fetchone()
            return User(**dict(row)) if row else None
        finally:
            conn.close()

    def get_by_id(self, user_id: int) -> Optional[User]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cur.fetchone()
            return User(**dict(row)) if row else None
        finally:
            conn.close()

