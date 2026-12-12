# Nastrader

A small paper-trading bot for the Nasdaq 100 with a live news feed. It runs fully on its own: no accounts, no API keys, no real money.

Work in progress. The app is built feature by feature, see the commit history.

## What it does

- Live news feed for Nasdaq and US tech stocks from free RSS feeds, tagged positive, negative or neutral by keywords
- QQQ / US100 prices from yfinance, with a bundled sample CSV as fallback
- Moving-average crossover strategy on a paper account
- Your own paper account: buy and sell QQQ from the page, built for the phone (one big button, three order sizes)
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

## Paper trading from your phone

1. Open the page and stay on the **Trade** tab.
2. Pick $2,000, $5,000 or $10,000 and tap **Buy**. A 2% stop-loss is set for you.
3. Tap **Sell** to close.

The account starts with $100,000 of paper money and is saved in `data/account.json` (not in git). Orders fill at the latest yfinance price, which can be delayed; while the US market is closed that is the last close. The stop-loss is checked once a minute while the app runs, so a fill can be below the stop. Orders are paused if only the sample data is available. There is no login, so run it on a private network only.

## Optional AI opinion

Off by default. To turn it on, start the app with a Claude API key:

```
AI_API_KEY=your-key-here python app.py
```

The Bot tab then shows a buy, sell or hold opinion with a short reason, based on recent closes, the two moving averages and the latest headlines. It is advice only and never places an order. Calls cost money, so one answer is reused for 15 minutes. `AI_MODEL` picks a different model.

## Optional broker adapter

Off by default. `broker.py` shows where a real broker would plug in. The only adapter is a dry run that logs each order it would send; it connects nowhere and uses no real money.

```
BROKER=dryrun python app.py
```

Each buy, sell and stop-loss on your paper account then writes a line such as `dry-run order: buy 7 QQQ` to the server log. The paper account behaves the same either way.

## Disclaimer

Paper-trading showcase only. Not financial advice. The strategy is a generic moving-average example, not a real trading system.

## License

MIT
