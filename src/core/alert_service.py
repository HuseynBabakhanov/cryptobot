"""Formatting and dispatching strategy alerts."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from notifications.telegram_bot import TelegramBot
from strategies.base import StrategyResult


@dataclass
class AlertService:
    bot: TelegramBot

    def format_alert(self, result: StrategyResult) -> str:
        return (
            f"\u26a0\ufe0f {result.strategy} сигнал\n"
            f"Инструмент: {result.symbol}\n"
            f"Сила: {result.score:.2%}\n"
            f"Комментарий: {result.rationale}"
        )

    def send_alerts(self, results: Iterable[StrategyResult]) -> None:
        for result in results:
            message = self.format_alert(result)
            self.bot.send_message(message)
