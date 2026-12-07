import prices
from strategy import get_signals, moving_average


def test_moving_average():
    assert moving_average([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5]


def test_buy_when_fast_crosses_above():
    closes = [10] * 6 + [20] * 4
    signals = get_signals(closes, fast=2, slow=5)
    assert signals.count("buy") == 1 and "sell" not in signals


def test_sell_when_fast_crosses_below():
    closes = [20] * 6 + [10] * 4
    signals = get_signals(closes, fast=2, slow=5)
    assert signals.count("sell") == 1 and "buy" not in signals


def test_flat_prices_hold():
    assert set(get_signals([5] * 20, fast=2, slow=5)) == {"hold"}


def test_short_series_holds():
    assert set(get_signals([1, 2, 3])) == {"hold"}


def test_sample_data_gives_signals():
    closes = [r["close"] for r in prices.load_sample()]
    signals = get_signals(closes)
    assert len(signals) == len(closes)
    assert "buy" in signals or "sell" in signals
