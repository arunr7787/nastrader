"""Optional broker adapter. Off unless BROKER is set.

Only a dry run exists: it logs the order it would send. A real broker would be
one more function here. Nothing connects anywhere and no real money is involved.
"""
import logging
import os

log = logging.getLogger(__name__)


def dry_run(order):
    log.warning("dry-run order: %(side)s %(shares)s %(symbol)s", order)


BROKERS = {"dryrun": dry_run}


def mirror(trade, symbol="QQQ"):
    """Pass a filled paper trade on to the broker. Returns the order sent, if any."""
    send = BROKERS.get(os.environ.get("BROKER", ""))
    if not send or not trade:
        return None
    order = {"symbol": symbol, "side": trade["side"], "shares": trade["shares"]}
    try:
        send(order)
    except Exception:
        # the paper trade is already saved; a broker problem must not undo or fail it
        log.exception("broker order failed")
        return None
    return order
