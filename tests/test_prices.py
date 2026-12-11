import prices


def test_sample_loads():
    rows = prices.load_sample()
    assert len(rows) >= 100
    assert set(rows[0]) == {"date", "close"}
    assert all(r["close"] > 0 for r in rows)


def test_falls_back_to_sample(monkeypatch):
    def boom(symbol, days):
        raise RuntimeError("offline")

    monkeypatch.setattr(prices, "load_live", boom)
    rows, source = prices.get_prices()
    assert source == "sample"
    assert rows == prices.load_sample()


def test_uses_live_when_available(monkeypatch):
    monkeypatch.setattr(prices, "load_live", lambda s, d: [{"date": "2026-01-02", "close": 1.0}])
    assert prices.get_prices() == ([{"date": "2026-01-02", "close": 1.0}], "yfinance")


def test_quote_falls_back_and_is_cached(monkeypatch):
    calls = []

    def boom(symbol):
        calls.append(symbol)
        raise RuntimeError("offline")

    monkeypatch.setattr(prices, "load_quote", boom)
    prices._quotes.clear()
    assert prices.get_quote()["source"] == "sample"
    prices.get_quote()
    assert len(calls) == 1
    prices._quotes.clear()
