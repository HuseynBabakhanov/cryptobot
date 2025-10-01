"""False breakout strategy implementation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .base import Candle, StrategyResult


@dataclass
class FalseBreakoutStrategy:
    name: str = "false_breakout"
    lookback: int = 15

    def evaluate(self, symbol: str, candles: List[Candle]) -> StrategyResult:
        if len(candles) < self.lookback + 2:
            return StrategyResult(symbol, self.name, False, 0.0, "Недостаточно данных")
        zone = candles[-(self.lookback + 2):-1]
        last = candles[-1]
        resistance = max(c.high for c in zone)
        support = min(c.low for c in zone)
        touched_resistance = last.high > resistance and last.close < resistance
        touched_support = last.low < support and last.close > support
        triggered = touched_resistance or touched_support
        if triggered:
            level = resistance if touched_resistance else support
            score = abs(last.close - level) / level if level else 0.0
        else:
            score = 0.0
        rationale = "Ложный пробой уровня" if triggered else "Нет ложного выноса"
        return StrategyResult(symbol, self.name, triggered, score, rationale)
