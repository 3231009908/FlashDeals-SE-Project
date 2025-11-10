"""Notification service simulating async send operations."""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from ..config import LOG_DIR


@dataclass
class Notification:
    """Represents a notification to be sent asynchronously."""

    user_id: int
    message: str
    created_at: str


class NotificationService:
    """A background worker that processes notifications.

    For the prototype, notifications are appended to a log file and simulated
    via `time.sleep` to emulate IO latency.
    """

    def __init__(self) -> None:
        self._queue: "queue.Queue[Notification]" = queue.Queue()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._running = False
        self._log_file: Path = LOG_DIR / "notifications.log"

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._thread.start()

    def stop(self) -> None:
        self._running = False

    def enqueue(self, notification: Notification) -> None:
        self._queue.put(notification)

    def _run(self) -> None:
        while self._running:
            try:
                notif: Notification = self._queue.get(timeout=0.2)
            except queue.Empty:
                continue
            # Simulate sending by appending to a file with latency.
            time.sleep(0.1)
            self._log_file.parent.mkdir(parents=True, exist_ok=True)
            with self._log_file.open("a", encoding="utf-8") as f:
                f.write(f"[{notif.created_at}] -> user:{notif.user_id} :: {notif.message}\n")

