import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import ai

ROWS = [{"date": f"d{i}", "close": 100.0 + i} for i in range(40)]
NEWS = [{"title": "Chip stocks rally"}]


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    ai._cache.update(time=0, result=None)
    # no test may reach the network
    monkeypatch.setattr(ai, "ask_model", lambda prompt: pytest.fail("unexpected call"))


def test_off_without_key():
    assert ai.opinion(ROWS, NEWS) == {"enabled": False}


def test_prompt_has_prices_averages_and_headlines():
    text = ai.build_prompt(ROWS, NEWS)
    assert "139.0" in text and "10-day average: 134.50" in text and "Chip stocks rally" in text


def test_answer_is_returned_and_cached(monkeypatch):
    calls = []

    def fake(prompt):
        calls.append(prompt)
        return ai.Opinion(decision="hold", reason="Flat.")

    monkeypatch.setenv("AI_API_KEY", "test-value")
    monkeypatch.setattr(ai, "ask_model", fake)
    assert ai.opinion(ROWS, NEWS) == {"enabled": True, "decision": "hold", "reason": "Flat."}
    ai.opinion(ROWS, NEWS)
    assert len(calls) == 1


def test_failure_does_not_break_the_page(monkeypatch):
    def fake(prompt):
        raise RuntimeError("down")

    monkeypatch.setenv("AI_API_KEY", "test-value")
    monkeypatch.setattr(ai, "ask_model", fake)
    assert ai.opinion(ROWS, NEWS)["error"]


def test_route_is_off_by_default(monkeypatch):
    import app as app_module

    # off means no price or news fetch either
    monkeypatch.setattr(app_module.prices, "get_prices", lambda: pytest.fail("fetched"))
    assert app_module.app.test_client().get("/api/ai").get_json() == {"enabled": False}
