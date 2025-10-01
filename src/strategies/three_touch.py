"""Three-touch breakout strategy implementation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .base import Candle, StrategyResult


@dataclass
class ThreeTouchBreakoutStrategy:
    """Detects breakouts that follow at least three touches of a key level."""

    name: str = "three_touch_breakout"
    lookback: int = 30
    tolerance: float = 0.002  # 0.2% price tolerance for counting touches

    def _count_touches(self, candles: List[Candle], level: float, *, attr: str) -> int:
        if level == 0:
            return 0
        tolerance_value = abs(level) * self.tolerance
        touches = 0
        for candle in candles:
            value = getattr(candle, attr)
            if abs(value - level) <= tolerance_value:
                touches += 1
        return touches

    def evaluate(self, symbol: str, candles: List[Candle]) -> StrategyResult:
        if len(candles) < self.lookback + 1:
            return StrategyResult(symbol, self.name, False, 0.0, "Недостаточно данных")

        window = candles[-(self.lookback + 1):-1]
        last = candles[-1]

        resistance = max(c.high for c in window)
        support = min(c.low for c in window)

        touches_resistance = self._count_touches(window, resistance, attr="high")
        touches_support = self._count_touches(window, support, attr="low")

        breakout_up = touches_resistance >= 3 and last.close > resistance
        breakout_down = touches_support >= 3 and last.close < support
        triggered = breakout_up or breakout_down

        if triggered:
            level = resistance if breakout_up else support
            touches = touches_resistance if breakout_up else touches_support
            direction = "вверх" if breakout_up else "вниз"
            score = abs(last.close - level) / abs(level) if level else 0.0
            rationale = f"Пробой уровня {direction} после {touches} касаний"
        else:
            score = 0.0
            rationale = "Нет пробоя после касаний уровня"

        return StrategyResult(symbol, self.name, triggered, score, rationale)
