"""Product trade info domain model definition."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ProductTradeInfo:
    """Represents dynamic trading info for a product."""

    product_id: int
    price: float
    stock: int
    status: str  # 'pending_review', 'on_sale', 'sold', 'archived'
    updated_at: str

