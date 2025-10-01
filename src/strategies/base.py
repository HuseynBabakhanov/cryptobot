"""Common strategy interfaces and helpers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Protocol, Sequence


@dataclass
class Candle:
    open_time: int
    open: float
    high: float
    low: float
    close: float
    volume: float

    @classmethod
    def from_klines(cls, raw: Sequence[str]) -> "Candle":
        return cls(
            open_time=int(raw[0]),
            open=float(raw[1]),
            high=float(raw[2]),
            low=float(raw[3]),
            close=float(raw[4]),
            volume=float(raw[5]),
        )


@dataclass
class StrategyResult:
    symbol: str
    strategy: str
    triggered: bool
    score: float
    rationale: str


class Strategy(Protocol):
    name: str

    def evaluate(self, symbol: str, candles: List[Candle]) -> StrategyResult:
        ...
