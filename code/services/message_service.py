"""Message center service for buyer-seller communications."""

from __future__ import annotations

import time
from typing import List

from ..repositories.message_repository import MessageRepository
from ..services.notification_service import Notification, NotificationService


class MessageService:
    """Provides message creation and listing for buyer/seller roles."""

    def __init__(self, repo: MessageRepository, notifier: NotificationService):
        self._repo = repo
        self._notifier = notifier

    def send_message(self, *, buyer_id: int, seller_id: int, product_id: int, role: str, content: str) -> int:
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        message_id = self._repo.add(buyer_id, seller_id, product_id, role, content, now)
        # Notify the other party asynchronously
        target_user = seller_id if role == "buyer" else buyer_id
        self._notifier.enqueue(Notification(user_id=target_user, message=f"新消息: {content}", created_at=now))
        return message_id

    def list_as_buyer(self, user_id: int):
        return self._repo.list_for_user_as_buyer(user_id)

    def list_as_seller(self, user_id: int):
        return self._repo.list_for_user_as_seller(user_id)

