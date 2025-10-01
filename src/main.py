"""Entry point for running the screener loop."""
from __future__ import annotations

import asyncio
import logging
from typing import List

from config.settings import settings
from core.alert_service import AlertService
from core.screener import Screener
from exchange.binance_futures_client import BinanceFuturesClient
from notifications.telegram_bot import TelegramBot
from strategies.base import StrategyResult
from strategies.breakout import BreakoutStrategy
from strategies.false_breakout import FalseBreakoutStrategy
from strategies.squeeze_breakout import SqueezeBreakoutStrategy
from strategies.three_touch import ThreeTouchBreakoutStrategy

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)


async def run_once() -> List[StrategyResult]:
    client = BinanceFuturesClient(api_key=settings.binance_api_key, api_secret=settings.binance_api_secret)
    strategies = [
        BreakoutStrategy(),
        SqueezeBreakoutStrategy(),
        FalseBreakoutStrategy(),
        ThreeTouchBreakoutStrategy(),
    ]
    screener = Screener(client=client, settings=settings, strategies=strategies)
    results = screener.run()
    if settings.telegram_bot_token and settings.telegram_chat_id:
        bot = TelegramBot(token=settings.telegram_bot_token, chat_id=settings.telegram_chat_id)
        AlertService(bot=bot).send_alerts(results)
    else:
        for result in results:
            LOGGER.info("%s", result)
    return results


async def main() -> None:
    while True:
        try:
            await run_once()
        except Exception as exc:  # noqa: BLE001 - top-level logging
            LOGGER.exception("Ошибка во время цикла: %s", exc)
        await asyncio.sleep(settings.poll_interval_seconds)


if __name__ == "__main__":
    asyncio.run(main())
