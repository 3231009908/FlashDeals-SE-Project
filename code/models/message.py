"""Message domain model definition."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Message:
    """Represents a lightweight chat message between buyer and seller."""

    id: int
    buyer_id: int
    seller_id: int
    product_id: int
    role: str  # 'buyer' or 'seller'
    content: str
    read: int
    created_at: str

