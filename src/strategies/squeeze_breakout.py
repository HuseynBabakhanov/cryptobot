"""Squeeze breakout strategy implementation."""
from __future__ import annotations

from dataclasses import dataclass
from statistics import pstdev
from typing import List

from .base import Candle, StrategyResult


@dataclass
class SqueezeBreakoutStrategy:
    name: str = "squeeze_breakout"
    window: int = 20

    def evaluate(self, symbol: str, candles: List[Candle]) -> StrategyResult:
        if len(candles) < self.window + 1:
            return StrategyResult(symbol, self.name, False, 0.0, "Недостаточно данных")
        window_candles = candles[-(self.window + 1):-1]
        ranges = [c.high - c.low for c in window_candles]
        compression = pstdev(ranges) if len(ranges) > 1 else 0.0
        last_range = candles[-1].high - candles[-1].low
        avg_range = sum(ranges) / len(ranges) if ranges else 0.0
        triggered = compression < avg_range * 0.5 and last_range > avg_range * 1.2 if avg_range else False
        score = last_range / avg_range - 1 if triggered and avg_range else 0.0
        rationale = "Резкое расширение диапазона" if triggered else "Нет импульса"
        return StrategyResult(symbol, self.name, triggered, score, rationale)
