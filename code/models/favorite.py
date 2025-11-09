"""Favorite relation domain model definition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass
class Favorite:
    """Represents a user's favorite of a product."""

    user_id: int
    product_id: int
    created_at: str

    @property
    def key(self) -> Tuple[int, int]:
        """Return a composite key identifying this favorite relation."""
        return (self.user_id, self.product_id)

