"""User domain model definition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """Represents a platform user with authentication and profile fields."""

    id: int
    username: str
    password_hash: str
    phone: str
    avatar_url: Optional[str]
    nickname: Optional[str]
    created_at: str

