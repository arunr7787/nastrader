import os
import threading
import time

from flask import Flask, jsonify, render_template, request

import account
import ai
import broker
import news
import prices
import trader

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/prices")
def api_prices():
    rows, source = prices.get_prices()
    return jsonify(source=source, symbol="QQQ", rows=rows)


@app.route("/api/news")
def api_news():
    return jsonify(items=news.get_news())


@app.route("/api/trading")
def api_trading():
    rows, source = prices.get_prices()
    return jsonify(source=source, **trader.run(rows))


@app.route("/api/ai")
def api_ai():
    if not ai.enabled():
        return jsonify(enabled=False)
    rows, _ = prices.get_prices()
    return jsonify(ai.opinion(rows, news.get_news()))


def account_view(**extra):
    quote = prices.get_quote()
    broker.mirror(account.check_stop(quote))
    return jsonify(symbol="QQQ", quote=quote, **account.snapshot(quote), **extra)


def order(action):
    # JSON only: other websites cannot send it to us without a CORS preflight
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error="Send a JSON body."), 400
    try:
        trade = action(body)
    except account.OrderError as e:
        return jsonify(error=str(e)), 400
    broker.mirror(trade)
    return account_view(filled=trade)


@app.route("/api/account")
def api_account():
    return account_view()


@app.post("/api/buy")
def api_buy():
    def action(body):
        amount = body.get("amount")
        if type(amount) not in (int, float):
            raise account.OrderError("Choose an amount.")
        return account.buy(prices.get_quote(), amount)

    return order(action)


@app.post("/api/sell")
def api_sell():
    return order(lambda body: account.sell(prices.get_quote()))


@app.post("/api/reset")
def api_reset():
    return order(lambda body: account.reset())


@app.route("/health")
def health():
    return jsonify(status="ok")


def watch_stop(every=60):
    """The stop-loss has to work while nobody has the page open."""
    while True:
        time.sleep(every)
        try:
            broker.mirror(account.check_stop(prices.get_quote()))
        except Exception:
            app.logger.exception("stop check failed")


if __name__ == "__main__":
    threading.Thread(target=watch_stop, daemon=True).start()
    # Bind all interfaces so LAN + Tailscale (http://bots:8801) work
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", 8801)),
        debug=False,
    )
