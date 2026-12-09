import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

client = app.test_client()


def page():
    return client.get("/").get_data(as_text=True)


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
