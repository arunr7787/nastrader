from simulator import Simulator


def test_buy_reduces_cash_and_opens_position():
    sim = Simulator(cash=10_000)
    trade = sim.buy("2026-01-05", 100, 20, 98, "fast MA crossed above slow")
    assert trade["side"] == "buy" and trade["reason"].startswith("fast")
    assert sim.cash == 8_000
    assert sim.position == {"shares": 20, "entry": 100, "stop": 98}


def test_sell_closes_position_with_pnl():
    sim = Simulator(cash=10_000)
    sim.buy("2026-01-05", 100, 20, 98, "entry")
    trade = sim.sell("2026-01-08", 110, "exit")
    assert trade["pnl"] == 200
    assert sim.position is None
    assert sim.cash == 10_200


def test_losing_trade():
    sim = Simulator(cash=10_000)
    sim.buy("2026-01-05", 100, 20, 98, "entry")
    assert sim.sell("2026-01-06", 97, "stop hit")["pnl"] == -60


def test_cannot_buy_without_cash():
    sim = Simulator(cash=1_000)
    assert sim.buy("2026-01-05", 100, 20, 98, "entry") is None
    assert sim.cash == 1_000 and sim.trades == []


def test_cannot_open_second_position():
    sim = Simulator(cash=10_000)
    sim.buy("2026-01-05", 100, 10, 98, "entry")
    assert sim.buy("2026-01-06", 101, 10, 99, "again") is None
    assert len(sim.trades) == 1


def test_sell_without_position():
    assert Simulator().sell("2026-01-05", 100, "exit") is None


def test_zero_shares_rejected():
    assert Simulator().buy("2026-01-05", 100, 0, 98, "entry") is None


def test_equity_includes_open_position():
    sim = Simulator(cash=10_000)
    sim.buy("2026-01-05", 100, 20, 98, "entry")
    assert sim.equity(105) == 10_100
    assert sim.equity(95) == 9_900


def test_pnl_on_day():
    sim = Simulator(cash=10_000)
    sim.buy("2026-01-05", 100, 20, 98, "entry")
    sim.sell("2026-01-05", 95, "stop hit")
    assert sim.pnl_on("2026-01-05") == -100
    assert sim.pnl_on("2026-01-06") == 0
