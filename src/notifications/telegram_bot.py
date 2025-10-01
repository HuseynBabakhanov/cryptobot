"""Simple Telegram Bot API wrapper."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import logging

import requests

LOGGER = logging.getLogger(__name__)


@dataclass
class TelegramBot:
    token: str
    chat_id: str
    timeout: int = 10

    def send_message(self, text: str, *, parse_mode: Optional[str] = None) -> None:
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {"chat_id": self.chat_id, "text": text}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        response = requests.post(url, json=payload, timeout=self.timeout)
        if response.status_code != 200:
            LOGGER.error("Telegram error %s: %s", response.status_code, response.text)
            raise RuntimeError(f"Failed to send message: {response.text}")
