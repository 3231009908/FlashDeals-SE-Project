"""Product domain model definition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    """Represents a product's static information."""

    id: int
    user_id: int
    title: str
    description: Optional[str]
    category_id: Optional[int]
    image_url: Optional[str]
    created_at: str

