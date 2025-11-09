"""Message repository for chat-like interactions."""

from __future__ import annotations

from typing import List

from ..db import get_connection
from ..models.message import Message


class MessageRepository:
    """Encapsulates data access for messages."""

    def add(
        self,
        buyer_id: int,
        seller_id: int,
        product_id: int,
        role: str,
        content: str,
        created_at: str,
    ) -> int:
        conn = get_connection()
        try:
            cur = conn.execute(
                "INSERT INTO messages (buyer_id, seller_id, product_id, role, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (buyer_id, seller_id, product_id, role, content, created_at),
            )
            conn.commit()
            return int(cur.lastrowid)
        finally:
            conn.close()

    def list_for_user_as_buyer(self, user_id: int) -> List[Message]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM messages WHERE buyer_id = ? ORDER BY id DESC", (user_id,))
            return [Message(**dict(row)) for row in cur.fetchall()]
        finally:
            conn.close()

    def list_for_user_as_seller(self, user_id: int) -> List[Message]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM messages WHERE seller_id = ? ORDER BY id DESC", (user_id,))
            return [Message(**dict(row)) for row in cur.fetchall()]
        finally:
            conn.close()

