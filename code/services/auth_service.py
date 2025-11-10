"""Authentication and user-related services."""

from __future__ import annotations

import hashlib
import time
from typing import Optional

from flask import session

from ..repositories.user_repository import UserRepository
from ..models.user import User


def _hash_password(password: str) -> str:
    """Return a SHA256 hash for a given password string."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class AuthService:
    """Provides user registration, login and session helpers."""

    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def register(self, username: str, password: str, phone: str, *, avatar_url: Optional[str] = None, nickname: Optional[str] = None) -> int:
        if self._user_repo.get_by_username(username):
            raise ValueError("用户名已存在")
        if self._user_repo.get_by_phone(phone):
            raise ValueError("手机号已被绑定")
        created_at = time.strftime("%Y-%m-%d %H:%M:%S")
        password_hash = _hash_password(password)
        return self._user_repo.create_user(username, password_hash, phone, avatar_url, nickname, created_at)

    def login(self, username_or_phone: str, password: str) -> User:
        # Try username first, then phone.
        user = self._user_repo.get_by_username(username_or_phone)
        if not user:
            user = self._user_repo.get_by_phone(username_or_phone)
        if not user:
            raise ValueError("用户不存在")
        if user.password_hash != _hash_password(password):
            raise ValueError("密码错误")
        # Set session
        session["user_id"] = user.id
        session["nickname"] = user.nickname or user.username
        return user

    def logout(self) -> None:
        session.pop("user_id", None)
        session.pop("nickname", None)

    def current_user(self) -> Optional[User]:
        user_id = session.get("user_id")
        if not user_id:
            return None
        return self._user_repo.get_by_id(int(user_id))

