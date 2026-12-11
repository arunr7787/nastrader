"""Your own paper account, driven from the web page and saved to a local file."""
import json
import os
import threading
from datetime import datetime
from pathlib import Path

import risk
from simulator import Simulator

STATE = Path(os.environ.get("ACCOUNT_FILE", Path(__file__).parent / "data" / "account.json"))
# the stop watcher and page requests can run at the same time
LOCK = threading.Lock()


class OrderError(Exception):
    pass


def load():
    sim = Simulator()
    if STATE.exists():
        saved = json.loads(STATE.read_text())
        sim.cash, sim.position, sim.trades = saved["cash"], saved["position"], saved["trades"]
    return sim


def save(sim):
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"cash": sim.cash, "position": sim.position, "trades": sim.trades}))
    os.replace(tmp, STATE)


def today():
    return datetime.now().strftime("%Y-%m-%d")


def blocked_reason(sim, quote):
    """Why a new buy is not allowed right now, or an empty string."""
    if quote["source"] == "sample":
        return "Live price unavailable. Orders are paused."
    if not risk.can_open(sim.pnl_on(today())):
        return f"Daily loss limit of ${risk.DAILY_LOSS_LIMIT} reached. Try again tomorrow."
    return ""


def buy(quote, usd):
    with LOCK:
        sim = load()
        price = quote["price"]
        if sim.position:
            raise OrderError("You already hold a position. Sell it first.")
        reason = blocked_reason(sim, quote)
        if reason:
            raise OrderError(reason)
        if not 0 < usd <= risk.POSITION_USD:
            raise OrderError(f"Amount must be between $1 and ${risk.POSITION_USD:,}.")
        shares = risk.position_size(price, usd)
        if shares < 1:
            raise OrderError("Amount is smaller than one share.")
        trade = sim.buy(today(), price, shares, risk.stop_price(price), "Manual buy")
        if not trade:
            raise OrderError("Not enough cash.")
        return _save_time(sim, trade)


def sell(quote, reason="Manual sell"):
    with LOCK:
        sim = load()
        # never close a real fill at a made-up sample price
        if quote["source"] == "sample":
            raise OrderError("Live price unavailable. Orders are paused.")
        trade = sim.sell(today(), quote["price"], reason)
        if not trade:
            raise OrderError("There is nothing to sell.")
        return _save_time(sim, trade)


def _save_time(sim, trade):
    trade["time"] = datetime.now().strftime("%H:%M")
    save(sim)
    return trade


def check_stop(quote):
    """Sell if the live price is at or below the stop. Returns the trade, if any."""
    pos = load().position
    if not pos or quote["source"] == "sample" or not risk.stop_hit(quote["price"], pos["stop"]):
        return None
    try:
        return sell(quote, f"Stop-loss hit: {quote['price']} <= {pos['stop']}")
    except OrderError:
        return None


def reset():
    with LOCK:
        save(Simulator())


def snapshot(quote):
    sim = load()
    price = quote["price"]
    pos = sim.position
    if pos:
        pos = dict(pos, value=round(price * pos["shares"], 2),
                   pnl=round((price - pos["entry"]) * pos["shares"], 2))
    equity = sim.equity(price)
    return {
        "position": pos,
        "trades": sim.trades,
        "cash": round(sim.cash, 2),
        "equity": equity,
        "total_pnl": round(equity - sim.start_cash, 2),
        "today_pnl": sim.pnl_on(today()),
        "blocked": blocked_reason(sim, quote),
    }
