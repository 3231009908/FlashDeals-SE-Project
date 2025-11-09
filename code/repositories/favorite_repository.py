"""Favorite repository for many-to-many relations."""

from __future__ import annotations

from typing import List

from ..db import get_connection


class FavoriteRepository:
    """Encapsulates data access for favorites relations."""

    def add(self, user_id: int, product_id: int, created_at: str) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "INSERT OR IGNORE INTO favorites (user_id, product_id, created_at) VALUES (?, ?, ?)",
                (user_id, product_id, created_at),
            )
            conn.commit()
        finally:
            conn.close()

    def remove(self, user_id: int, product_id: int) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "DELETE FROM favorites WHERE user_id = ? AND product_id = ?",
                (user_id, product_id),
            )
            conn.commit()
        finally:
            conn.close()

    def list_user_favorites(self, user_id: int) -> List[int]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT product_id FROM favorites WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
            return [int(row["product_id"]) for row in cur.fetchall()]
        finally:
            conn.close()

