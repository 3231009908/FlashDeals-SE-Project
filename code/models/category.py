"""Category domain model definition."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Category:
    """Represents a product category used for filtering and organization."""

    id: int
    name: str

