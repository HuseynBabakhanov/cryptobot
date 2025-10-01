from data.market_filters import filter_liquid_symbols


def test_filter_liquid_symbols() -> None:
    tickers = [
        {"symbol": "BTCUSDT", "quoteVolume": "500000000"},
        {"symbol": "ETHUSDT", "quoteVolume": "250000000"},
        {"symbol": "BNBUSDT", "quoteVolume": "350000000"},
    ]
    result = filter_liquid_symbols(tickers, min_volume_usdt=300_000_000)
    assert result == ["BTCUSDT", "BNBUSDT"]
