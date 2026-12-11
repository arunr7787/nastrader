import pytest

import account


@pytest.fixture(autouse=True)
def state(tmp_path, monkeypatch):
    monkeypatch.setattr(account, "STATE", tmp_path / "account.json")


def quote(price, source="yfinance"):
    return {"price": price, "time": 1, "source": source, "prev_close": price}


def test_buy_is_saved_with_stop():
    account.buy(quote(500), 10_000)
    snap = account.snapshot(quote(510))
    assert snap["position"]["shares"] == 20 and snap["position"]["stop"] == 490.0
    assert snap["position"]["pnl"] == 200 and snap["total_pnl"] == 200


def test_sell_books_profit():
    account.buy(quote(500), 5_000)
    assert account.sell(quote(520))["pnl"] == 200
    snap = account.snapshot(quote(520))
    assert snap["position"] is None and snap["cash"] == 100_200
    assert [t["side"] for t in snap["trades"]] == ["buy", "sell"]
    assert all(t["time"] for t in snap["trades"])


@pytest.mark.parametrize("usd", [0, -100, 10_001, 100])
def test_bad_amount_rejected(usd):
    with pytest.raises(account.OrderError):
        account.buy(quote(500), usd)
    assert account.snapshot(quote(500))["trades"] == []


def test_one_position_at_a_time():
    account.buy(quote(500), 2_000)
    with pytest.raises(account.OrderError):
        account.buy(quote(500), 2_000)


def test_nothing_to_sell():
    with pytest.raises(account.OrderError):
        account.sell(quote(500))


def test_no_orders_on_sample_prices():
    with pytest.raises(account.OrderError):
        account.buy(quote(500, "sample"), 5_000)
    account.buy(quote(500), 5_000)
    with pytest.raises(account.OrderError):
        account.sell(quote(600, "sample"))
    assert account.check_stop(quote(100, "sample")) is None


def test_stop_loss_sells():
    account.buy(quote(500), 10_000)
    assert account.check_stop(quote(495)) is None
    assert account.check_stop(quote(489))["reason"].startswith("Stop-loss")
    assert account.snapshot(quote(489))["position"] is None


def test_daily_loss_limit_blocks_buying():
    account.buy(quote(500), 10_000)
    account.sell(quote(480))
    assert "Daily loss limit" in account.snapshot(quote(480))["blocked"]
    with pytest.raises(account.OrderError):
        account.buy(quote(480), 2_000)


def test_reset():
    account.buy(quote(500), 10_000)
    account.reset()
    snap = account.snapshot(quote(500))
    assert snap["cash"] == 100_000 and snap["trades"] == [] and snap["position"] is None
