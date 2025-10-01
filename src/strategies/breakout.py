"""Breakout strategy implementation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .base import Candle, StrategyResult


@dataclass
class BreakoutStrategy:
    name: str = "breakout"
    lookback: int = 20

    def evaluate(self, symbol: str, candles: List[Candle]) -> StrategyResult:
        if len(candles) < self.lookback + 1:
            return StrategyResult(symbol, self.name, False, 0.0, "Недостаточно данных")
        recent = candles[-(self.lookback + 1):-1]
        last = candles[-1]
        resistance = max(c.high for c in recent)
        prev_close = recent[-1].close
        triggered = last.close > resistance and last.close > prev_close
        score = (last.close - resistance) / resistance if triggered else 0.0
        rationale = "Пробой сопротивления" if triggered else "Цена ниже ключевого уровня"
        return StrategyResult(symbol, self.name, triggered, score, rationale)
