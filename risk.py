POSITION_USD = 10_000    # fixed size per trade
STOP_LOSS_PCT = 0.02     # every trade gets a stop 2% below entry
DAILY_LOSS_LIMIT = 300   # stop opening trades after losing this much in a day


def position_size(price, usd=POSITION_USD):
    """Whole shares for a fixed dollar amount."""
    if price <= 0:
        return 0
    return int(usd // price)


def stop_price(entry, pct=STOP_LOSS_PCT):
    return round(entry * (1 - pct), 2)


def stop_hit(price, stop):
    return price <= stop


def daily_limit_hit(pnl_today, limit=DAILY_LOSS_LIMIT):
    return pnl_today <= -limit


def can_open(pnl_today):
    """Entry check used before every buy."""
    return not daily_limit_hit(pnl_today)
