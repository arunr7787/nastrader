import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

client = app.test_client()


def page():
    """The page plus its stylesheet and scripts."""
    paths = ["/", "/static/style.css", "/static/app.js", "/static/trade.js"]
    return "".join(client.get(p).get_data(as_text=True) for p in paths)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_index_loads():
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "<title>Nastrader</title>" in html
    assert "<h1>Nastrader</h1>" in html


def test_all_sections_present():
    html = page()
    for name in ["chart", "news", "position", "trades", "log"]:
        assert f'id="{name}"' in html, name


def test_dark_theme():
    html = page()
    assert "--bg: #070708" in html
    assert "background: var(--bg)" in html


def test_fonts_referenced():
    html = page()
    assert "fonts.googleapis.com" in html
    assert "Hanken+Grotesk" in html and "JetBrains+Mono" in html
    assert '"Hanken Grotesk"' in html


def test_layout_grid_and_responsive():
    html = page()
    assert "display: grid" in html
    assert "grid-template-columns: 1fr 1fr" in html
    assert "@media (max-width: 800px)" in html
    assert "min-height: 56px" in html and "safe-area-inset-bottom" in html


def test_disclaimer_visible():
    assert "Not financial advice" in page()


def test_prices_api(monkeypatch):
    import app as app_module

    rows = [{"date": "2026-01-02", "close": 400.0}]
    monkeypatch.setattr(app_module.prices, "get_prices", lambda: (rows, "sample"))
    data = client.get("/api/prices").get_json()
    assert data["source"] == "sample" and data["rows"] == rows


def test_chart_markup():
    html = page()
    assert 'id="pricechart"' in html
    assert "chart.js" in html
    assert "/api/prices" in html
    assert "Price chart appears here" not in html


def test_news_api(monkeypatch):
    import app as app_module

    sample = [{"time": 1, "source": "T", "title": "Stock surges", "link": "http://x", "tag": "positive"}]
    monkeypatch.setattr(app_module.news, "get_news", lambda: sample)
    data = client.get("/api/news").get_json()
    assert data["items"][0]["tag"] == "positive"


def test_news_panel_markup():
    html = page()
    assert 'id="newslist"' in html
    assert "/api/news" in html
    assert ".tag.positive" in html and ".tag.negative" in html


def test_trading_api(monkeypatch):
    import app as app_module

    monkeypatch.setattr(app_module.prices, "get_prices", lambda: (prices_sample(), "sample"))
    data = client.get("/api/trading").get_json()
    assert set(data) >= {"position", "trades", "log", "equity", "cash", "source"}
    assert len([e for e in data["log"] if e["action"] in ("buy", "sell")]) == len(data["trades"])


def test_order_buttons_present():
    html = page()
    for el in ('id="action"', 'id="amounts"', 'data-view="trade"', "/api/buy", "/api/sell"):
        assert el in html, el


def test_buy_and_sell_over_http(tmp_path, monkeypatch):
    import app as app_module

    quote = {"price": 500.0, "time": 1, "source": "yfinance", "prev_close": 499.0}
    monkeypatch.setattr(app_module.account, "STATE", tmp_path / "account.json")
    monkeypatch.setattr(app_module.prices, "get_quote", lambda: quote)

    data = client.post("/api/buy", json={"amount": 5000}).get_json()
    assert data["filled"]["shares"] == 10 and data["position"]["stop"] == 490.0
    assert client.post("/api/buy", json={"amount": 5000}).status_code == 400
    assert client.post("/api/sell", json={}).get_json()["position"] is None
    assert client.get("/api/account").get_json()["cash"] == 100_000


def test_orders_need_json(tmp_path, monkeypatch):
    import app as app_module

    monkeypatch.setattr(app_module.account, "STATE", tmp_path / "account.json")
    assert client.post("/api/buy", data={"amount": "5000"}).status_code == 400
    assert client.post("/api/reset").status_code == 400
    assert client.post("/api/buy", json={"amount": "5000"}).status_code == 400


def prices_sample():
    import prices

    return prices.load_sample()


def test_trading_panels_markup():
    html = page()
    for el in ('id="positionbox"', 'id="tradesbox"', 'id="logbox"', "/api/trading"):
        assert el in html
    for old in ("No open position.</p>", "Reasons for each trade are listed here"):
        assert old not in html
    assert "table {" in html and ".stats" in html


def test_tap_targets():
    css = client.get("/static/style.css").get_data(as_text=True)
    for selector in ("button", ".item a", ".link"):
        rule = re.search(rf"^{re.escape(selector)} \{{[^}}]*\}}", css, re.M).group()
        assert "min-height: 44px" in rule, selector


def test_text_contrast():
    css = client.get("/static/style.css").get_data(as_text=True)
    colors = dict(re.findall(r"--(\w+): (#[0-9a-f]{6})", css))

    def luminance(color):
        parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    # WCAG AA for normal text
    for name in ("text", "muted", "accent", "up", "down"):
        ratio = (luminance(colors[name]) + 0.05) / (luminance(colors["panel"]) + 0.05)
        assert ratio >= 4.5, name


def test_chart_labels_stay_readable():
    js = client.get("/static/app.js").get_data(as_text=True)
    assert "maxRotation: 0" in js and "shortDate" in js
