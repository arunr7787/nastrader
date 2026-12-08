import os

from flask import Flask, jsonify, render_template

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


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    # Bind all interfaces so LAN + Tailscale (http://bots:8801) work
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", 8801)),
        debug=False,
    )
