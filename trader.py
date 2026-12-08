import risk
from simulator import Simulator
from strategy import get_signals


def run(rows, fast=10, slow=30):
    """Replay the price rows bar by bar: strategy decides, risk rules can veto."""
    sim = Simulator()
    log = []
    closes = [r["close"] for r in rows]
    signals = get_signals(closes, fast, slow)

    for row, signal in zip(rows, signals):
        date, price = row["date"], row["close"]
        pos = sim.position

        if pos and risk.stop_hit(price, pos["stop"]):
            t = sim.sell(date, price, f"Stop-loss hit: {price} <= {pos['stop']}")
            log.append({"date": date, "action": "sell", "reason": t["reason"]})
        elif signal == "sell" and pos:
            t = sim.sell(date, price, f"Fast MA crossed below slow MA ({fast}/{slow})")
            log.append({"date": date, "action": "sell", "reason": t["reason"]})
        elif signal == "buy" and not pos:
            if not risk.can_open(sim.pnl_on(date)):
                log.append({"date": date, "action": "skip",
                            "reason": f"Buy signal skipped: daily loss limit {risk.DAILY_LOSS_LIMIT} reached"})
                continue
            shares = risk.position_size(price)
            stop = risk.stop_price(price)
            t = sim.buy(date, price, shares, stop,
                        f"Fast MA crossed above slow MA ({fast}/{slow}); stop {stop}")
            if t:
                log.append({"date": date, "action": "buy", "reason": t["reason"]})

    last = closes[-1] if closes else 0
    return {
        "position": sim.position,
        "trades": sim.trades,
        "log": log,
        "cash": round(sim.cash, 2),
        "equity": sim.equity(last),
        "start_cash": sim.start_cash,
        "last_price": last,
    }
