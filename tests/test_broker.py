import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import app as app_module
import broker

TRADE = {"side": "buy", "shares": 10, "price": 500.0}


@pytest.fixture
def sent(monkeypatch):
    orders = []
    monkeypatch.setitem(broker.BROKERS, "dryrun", orders.append)
    monkeypatch.delenv("BROKER", raising=False)
    return orders


@pytest.fixture
def client(tmp_path, monkeypatch):
    quote = {"price": 500.0, "time": 1, "source": "yfinance", "prev_close": 499.0}
    monkeypatch.setattr(app_module.account, "STATE", tmp_path / "account.json")
    monkeypatch.setattr(app_module.prices, "get_quote", lambda: quote)
    return app_module.app.test_client()


def test_off_by_default(sent):
    assert broker.mirror(TRADE) is None and sent == []


def test_unknown_name_stays_off(sent, monkeypatch):
    monkeypatch.setenv("BROKER", "nope")
    assert broker.mirror(TRADE) is None and sent == []


def test_dry_run_sends_side_and_size(sent, monkeypatch):
    monkeypatch.setenv("BROKER", "dryrun")
    broker.mirror(TRADE)
    assert sent == [{"symbol": "QQQ", "side": "buy", "shares": 10}]


def test_page_orders_are_mirrored(sent, client, monkeypatch):
    monkeypatch.setenv("BROKER", "dryrun")
    client.post("/api/buy", json={"amount": 5000})
    client.post("/api/sell", json={})
    assert [o["side"] for o in sent] == ["buy", "sell"]
    client.post("/api/sell", json={})   # nothing to sell, nothing sent
    assert len(sent) == 2


def test_stop_loss_sell_is_mirrored(sent, client, monkeypatch):
    monkeypatch.setenv("BROKER", "dryrun")
    client.post("/api/buy", json={"amount": 5000})
    low = {"price": 400.0, "time": 2, "source": "yfinance", "prev_close": 499.0}
    monkeypatch.setattr(app_module.prices, "get_quote", lambda: low)
    assert client.get("/api/account").get_json()["position"] is None
    assert [o["side"] for o in sent] == ["buy", "sell"]


def test_broker_failure_keeps_the_paper_trade(client, monkeypatch):
    def fail(order):
        raise RuntimeError("down")

    monkeypatch.setitem(broker.BROKERS, "dryrun", fail)
    monkeypatch.setenv("BROKER", "dryrun")
    r = client.post("/api/buy", json={"amount": 5000})
    assert r.status_code == 200 and r.get_json()["position"]["shares"] == 10
