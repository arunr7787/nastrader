import csv
import time
from pathlib import Path

SAMPLE = Path(__file__).parent / "data" / "sample_qqq.csv"
_quotes = {}


def load_sample():
    with open(SAMPLE) as f:
        return [{"date": r["date"], "close": float(r["close"])} for r in csv.DictReader(f)]


def load_live(symbol, days):
    # imported here so the app still runs if yfinance is missing
    import yfinance

    df = yfinance.Ticker(symbol).history(period=f"{days}d")
    if df.empty:
        raise ValueError("no data")
    return [{"date": d.strftime("%Y-%m-%d"), "close": round(float(c), 2)}
            for d, c in df["Close"].items()]


def get_prices(symbol="QQQ", days=120):
    """Return (rows, source). Falls back to the bundled sample on any failure."""
    try:
        return load_live(symbol, days), "yfinance"
    except Exception:
        return load_sample(), "sample"


def load_quote(symbol):
    import yfinance

    df = yfinance.Ticker(symbol).history(period="5d", interval="1m")
    if df.empty:
        raise ValueError("no data")
    last = df.index[-1]
    price = round(float(df["Close"].iloc[-1]), 2)
    before = df[df.index.date < last.date()]["Close"]
    return {"price": price, "time": int(last.timestamp()), "source": "yfinance",
            "prev_close": round(float(before.iloc[-1]), 2) if len(before) else price}


def get_quote(symbol="QQQ", max_age=15):
    """Latest price for orders, cached briefly so the page can poll it."""
    hit = _quotes.get(symbol)
    if hit and time.time() - hit[0] < max_age:
        return hit[1]
    try:
        quote = load_quote(symbol)
    except Exception:
        rows = load_sample()
        quote = {"price": rows[-1]["close"], "time": 0, "source": "sample",
                 "prev_close": rows[-2]["close"]}
    _quotes[symbol] = (time.time(), quote)
    return quote
