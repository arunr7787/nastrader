class Simulator:
    """Paper account: one long position at a time, fills at the price given."""

    def __init__(self, cash=100_000):
        self.start_cash = cash
        self.cash = cash
        self.position = None   # {"shares", "entry", "stop"}
        self.trades = []

    def buy(self, date, price, shares, stop, reason):
        cost = price * shares
        if self.position or shares <= 0 or cost > self.cash:
            return None
        self.cash -= cost
        self.position = {"shares": shares, "entry": price, "stop": stop}
        return self._record(date, "buy", price, shares, 0.0, reason)

    def sell(self, date, price, reason):
        if not self.position:
            return None
        pos = self.position
        pnl = round((price - pos["entry"]) * pos["shares"], 2)
        self.cash += price * pos["shares"]
        self.position = None
        return self._record(date, "sell", price, pos["shares"], pnl, reason)

    def equity(self, price):
        held = self.position["shares"] * price if self.position else 0
        return round(self.cash + held, 2)

    def pnl_on(self, date):
        """Realized profit/loss from sells on one day (for the daily loss limit)."""
        return round(sum(t["pnl"] for t in self.trades if t["date"] == date), 2)

    def _record(self, date, side, price, shares, pnl, reason):
        trade = {"date": date, "side": side, "price": price, "shares": shares,
                 "pnl": pnl, "reason": reason}
        self.trades.append(trade)
        return trade
