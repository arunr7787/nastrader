# nastrader

A small paper-trading bot for the Nasdaq 100 with a live news feed. It runs fully on its own: no accounts, no API keys, no real money.

Work in progress. The app is built feature by feature, see the commit history.

## What it does

- Live news feed for Nasdaq and US tech stocks from free RSS feeds, tagged positive, negative or neutral by keywords
- QQQ / US100 prices from yfinance, with a bundled sample CSV as fallback
- Moving-average crossover strategy on a paper account
- Fixed position size, a stop-loss on every trade and a daily loss limit
- Web page with the news feed, price chart, current position, trade history and the reason for each trade

## Run

Needs Python 3.10+.

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://bots:8801 (Tailscale / mobile) or http://127.0.0.1:8801 locally.
The app binds `0.0.0.0:8801`. Run the tests with `pytest`.

## Disclaimer

Paper-trading showcase only. Not financial advice. The strategy is a generic moving-average example, not a real trading system.

## License

MIT
