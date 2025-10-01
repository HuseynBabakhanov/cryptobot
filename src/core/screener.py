"""Market screener orchestrating strategies and filters."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from config.settings import Settings
from data.market_filters import filter_liquid_symbols
from exchange.binance_futures_client import BinanceFuturesClient
from strategies.base import Candle, Strategy, StrategyResult


@dataclass
class SymbolMarketData:
    symbol: str
    candles: List[Candle]


@dataclass
class Screener:
    client: BinanceFuturesClient
    settings: Settings
    strategies: Iterable[Strategy]

    def collect_market_data(self, symbols: Iterable[str], *, interval: str = "15m", limit: int = 150) -> List[SymbolMarketData]:
        market_data: List[SymbolMarketData] = []
        for symbol in symbols:
            raw_candles = self.client.get_klines(symbol, interval=interval, limit=limit)
            candles = [Candle.from_klines(c) for c in raw_candles]
            market_data.append(SymbolMarketData(symbol, candles))
        return market_data

    def run(self) -> List[StrategyResult]:
        tickers = self.client.get_ticker_24hr()
        liquid_symbols = filter_liquid_symbols(tickers, min_volume_usdt=self.settings.min_liquidity_usdt)
        results: List[StrategyResult] = []
        market_data = self.collect_market_data(liquid_symbols)
        for data in market_data:
            for strategy in self.strategies:
                results.append(strategy.evaluate(data.symbol, data.candles))
        return [result for result in results if result.triggered]
