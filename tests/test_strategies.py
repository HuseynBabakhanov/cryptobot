from strategies.base import Candle
from strategies.breakout import BreakoutStrategy
from strategies.false_breakout import FalseBreakoutStrategy
from strategies.squeeze_breakout import SqueezeBreakoutStrategy
from strategies.three_touch import ThreeTouchBreakoutStrategy


def make_candles(values):
    candles = []
    base_time = 0
    for close, high, low in values:
        candles.append(Candle(open_time=base_time, open=low, high=high, low=low, close=close, volume=1))
        base_time += 60_000
    return candles


def test_breakout_triggers_on_new_high() -> None:
    candles = make_candles([(10, 11, 9)] * 20 + [(12, 13, 11)])
    result = BreakoutStrategy(lookback=10).evaluate("TEST", candles)
    assert result.triggered


def test_squeeze_breakout_detects_wide_range() -> None:
    quiet = [(10, 10.5, 9.5)] * 20
    explosion = [(11, 13, 9)]
    candles = make_candles(quiet + explosion)
    result = SqueezeBreakoutStrategy(window=10).evaluate("TEST", candles)
    assert result.triggered


def test_false_breakout_detects_rejection() -> None:
    base = [(10, 11, 9)] * 16
    rejection = [(10.5, 15, 9.5)]
    candles = make_candles(base + rejection)
    result = FalseBreakoutStrategy(lookback=10).evaluate("TEST", candles)
    assert result.triggered


def test_three_touch_breakout_triggers_after_touches() -> None:
    base = [(100, 100, 99)] * 5
    touches = [
        (101, 102, 100),
        (100.5, 102, 99.5),
        (100.8, 102, 99.8),
    ]
    filler = [(99, 100, 98)] * 12
    breakout = [(103, 104, 101)]
    candles = make_candles(base + touches + filler + breakout)
    strategy = ThreeTouchBreakoutStrategy(lookback=20, tolerance=0.01)
    result = strategy.evaluate("TEST", candles)
    assert result.triggered
