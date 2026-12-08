import prices
import trader


def bars(closes):
    return [{"date": f"2026-01-{i + 1:02d}", "close": c} for i, c in enumerate(closes)]


def test_buys_on_cross_up_and_logs_reason():
    result = trader.run(bars([10] * 40 + [20] * 5), fast=2, slow=5)
    assert result["trades"][0]["side"] == "buy"
    assert "crossed above" in result["log"][0]["reason"]
    assert result["position"] is not None


def test_sells_on_cross_down():
    rows = bars([100] * 10 + [110] * 6 + [90] * 8)
    result = trader.run(rows, fast=2, slow=5)
    sides = [t["side"] for t in result["trades"]]
    assert sides[:2] == ["buy", "sell"]


def test_stop_loss_exits():
    rows = bars([100] * 10 + [105] * 6 + [100, 90, 80, 70])
    result = trader.run(rows, fast=2, slow=5)
    reasons = [e["reason"] for e in result["log"] if e["action"] == "sell"]
    assert any("Stop-loss" in r for r in reasons)


def test_every_trade_has_a_log_entry():
    result = trader.run(prices.load_sample())
    trades = [e for e in result["log"] if e["action"] in ("buy", "sell")]
    assert len(trades) == len(result["trades"])


def test_flat_prices_do_nothing():
    result = trader.run(bars([50] * 40))
    assert result["trades"] == [] and result["equity"] == result["start_cash"]


def test_empty_rows():
    result = trader.run([])
    assert result["trades"] == [] and result["last_price"] == 0
