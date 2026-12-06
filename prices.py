import csv
from pathlib import Path

SAMPLE = Path(__file__).parent / "data" / "sample_qqq.csv"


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
