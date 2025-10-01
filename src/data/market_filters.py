"""Market data filters to reduce the universe of tradable symbols."""
from __future__ import annotations

from typing import Iterable, List, Dict


def filter_liquid_symbols(ticker_data: Iterable[Dict[str, str]], *, min_volume_usdt: float) -> List[str]:
    """Return symbols whose reported quote volume exceeds ``min_volume_usdt``."""
    qualified = []
    for item in ticker_data:
        try:
            volume = float(item.get("quoteVolume", "0"))
        except (TypeError, ValueError):
            continue
        if volume >= min_volume_usdt:
            qualified.append(item.get("symbol", ""))
    return [symbol for symbol in qualified if symbol]
