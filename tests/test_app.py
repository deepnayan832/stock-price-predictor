import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import market_data
from predictor import evaluate_models


def test_dashboard_starts_without_requesting_market_data():
    app_path = Path(__file__).parents[1] / "app.py"

    app = AppTest.from_file(str(app_path), default_timeout=30).run()

    assert not app.exception
    assert any("Run prediction" in item.value for item in app.info)


def test_dashboard_rejects_invalid_ticker_before_fetching_data():
    app_path = Path(__file__).parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run()

    app.text_input[0].set_value("bad ticker")
    app.form_submit_button[0].click().run()

    assert not app.exception
    assert any("valid Yahoo Finance ticker" in item.value for item in app.error)


def test_dashboard_renders_forecast_and_refreshes_cached_history(monkeypatch):
    app_path = Path(__file__).parents[1] / "app.py"
    sessions = np.arange(180, dtype=float)
    prices = 100 + sessions * 0.2 + 8 * np.sin(sessions / 5)
    history = pd.DataFrame(
        {"Close": prices},
        index=pd.bdate_range("2024-01-01", periods=len(prices)),
    )
    fetch_calls = []

    def fake_fetch(symbol, period):
        fetch_calls.append((symbol, period))
        return history

    monkeypatch.setattr(market_data, "fetch_daily_history", fake_fetch)
    app = AppTest.from_file(str(app_path), default_timeout=30).run()
    app.text_input[0].set_value("TEST.DEMO")
    app.form_submit_button[0].click().run()

    assert not app.exception
    assert any("evaluation and forecast completed" in item.value for item in app.success)
    assert len(app.get("download_button")) == 1
    assert any("observations" in item.value for item in app.caption)
    assert fetch_calls == [("TEST.DEMO", "5y")]
    assert [tab.label for tab in app.tabs] == ["2D comparison", "3D comparison"]
    _, comparison_2d, comparison_3d = [json.loads(chart.proto.spec) for chart in app.get("plotly_chart")]
    assert [trace["type"] for trace in comparison_2d["data"]] == ["scatter", "scatter"]

    expected = evaluate_models(history["Close"]).test_predictions.tail(150)
    assert [trace["name"] for trace in comparison_3d["data"]] == expected.columns.tolist()
    for trace in comparison_3d["data"]:
        assert trace["type"] == "scatter3d"
        assert trace["x"] == expected.index.strftime("%Y-%m-%d").tolist()
        assert trace["y"] == [trace["name"]] * len(expected)
        assert trace["z"] == pytest.approx(expected[trace["name"]].tolist())

    app.form_submit_button[1].click().run()

    assert not app.exception
    assert fetch_calls == [("TEST.DEMO", "5y"), ("TEST.DEMO", "5y")]


def test_csv_formula_neutralization_and_walk_forward_export():
    import csv_export as stock_app

    assert stock_app.safe_csv_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert stock_app.safe_csv_cell("+1+1") == "'+1+1"
    assert stock_app.safe_csv_cell("-danger") == "'-danger"
    assert stock_app.safe_csv_cell("@SUM(A1)") == "'@SUM(A1)"
    assert stock_app.safe_csv_cell("  =1+2") == "'  =1+2"
    assert stock_app.safe_csv_cell(-12.5) == -12.5
    assert stock_app.safe_csv_cell(104.25) == 104.25

    df = pd.DataFrame(
        {
            "Actual": [100.0, 102.5],
            "Linear Regression": [101.2, 102.0],
        },
        index=pd.to_datetime(["2026-01-02", "2026-01-05"]),
    )
    csv_text = stock_app.format_walk_forward_csv(df)
    assert "Date,Actual,Linear Regression" in csv_text
    assert "2026-01-02,100.0,101.2" in csv_text


def test_showcase_csp_seo_and_security_assets():
    root = Path(__file__).parents[1]
    html = (root / "index.html").read_text(encoding="utf-8")
    assert "script-src 'self'" in html
    assert 'src="stock-3d-scene.js"' in html
    assert "<script>\n" not in html
    assert "./favicon.svg" in html
    assert 'class="skip-link"' in html
    for asset in ("favicon.svg", "robots.txt", "sitemap.xml", "SECURITY.md"):
        assert (root / asset).is_file(), f"Missing {asset}"


def test_pages_build_publishes_linked_assets():
    root = Path(__file__).parents[1]
    pages = (root / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    for asset in ("stock-3d-scene.js", "robots.txt", "sitemap.xml", "favicon.svg"):
        assert asset in pages
