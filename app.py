from __future__ import annotations

import inspect
import logging
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from csv_export import format_walk_forward_csv
from market_data import HISTORICAL_PERIODS, fetch_daily_history, validate_ticker_symbol

logger = logging.getLogger(__name__)

st.set_page_config(page_title="Stock Price Predictor", page_icon="📈", layout="wide")


def stretch_options(widget):
    """Use the modern width API when available, retaining Streamlit 1.42 support."""
    width = inspect.signature(widget).parameters.get("width")
    if width and width.default in ("stretch", "content"):
        return {"width": "stretch"}
    return {"use_container_width": True}


@st.fragment
def download_forecast(symbol: str, predictions: pd.DataFrame) -> None:
    """Keep the result visible when Streamlit reruns the download widget."""
    st.download_button(
        "Download walk-forward predictions CSV",
        data=format_walk_forward_csv(predictions),
        file_name=f"{symbol.lower().replace('^', 'idx_')}-walk-forward-predictions.csv",
        mime="text/csv",
    )



st.markdown(
    """
    <style>
    :root {
      color-scheme: dark;
      --stock-accent: #6ce9c2;
      --stock-line: rgba(148, 170, 205, .18);
      --stock-surface: rgba(9, 39, 32, .9);
    }
    .stApp {
      background:
        radial-gradient(ellipse at 78% 0%, rgba(29, 157, 129, .15), transparent 34rem),
        radial-gradient(ellipse at 4% 28%, rgba(87, 224, 187, .08), transparent 25rem),
        #041412;
    }
    [data-testid="stAppViewContainer"] { background: transparent; }
    [data-testid="stHeader"] {
      background: rgba(4,20,18,.95);
      backdrop-filter: blur(14px);
    }
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #101a2c, #0b1321);
      border-right: 1px solid var(--stock-line);
    }
    .block-container {
      max-width: 1480px;
      padding-top: 2.5rem;
      padding-bottom: 3rem;
    }
    h1, h2, h3 { letter-spacing: -.035em; }
    h1 { font-weight: 750; }
    [data-testid="stCaptionContainer"] { color: #b9d6cb; }
    code, [data-testid="stCaptionContainer"] code {
      color: #8af4d4 !important;
      background: rgba(15, 29, 48, 0.92) !important;
      padding: 2px 5px;
      border-radius: 5px;
    }
    [data-testid="stAlert"] {
      border: 1px solid var(--stock-line);
      border-radius: 14px;
      backdrop-filter: blur(14px);
    }
    [data-testid="stMetric"] {
      min-height: 128px;
      padding: 18px 20px;
      border: 1px solid var(--stock-line);
      border-radius: 18px;
      background: linear-gradient(145deg, rgba(19, 56, 50, .96), rgba(9, 38, 35, .94));
      box-shadow: 0 16px 34px rgba(0, 0, 0, .16), inset 0 1px 0 rgba(255, 255, 255, .035);
    }
    [data-testid="stMetricLabel"] { color: #b9d6cb; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #f4f7fc; font-weight: 750; }
    [data-testid="stPlotlyChart"] {
      overflow: hidden;
      border: 1px solid var(--stock-line);
      border-radius: 18px;
      background: var(--stock-surface);
      padding: 8px;
    }
    [data-testid="stDataFrame"] {
      overflow: hidden;
      border: 1px solid var(--stock-line);
      border-radius: 14px;
    }
    [data-testid="stExpander"] {
      border: 1px solid var(--stock-line);
      border-radius: 14px;
      background: rgba(9, 39, 32, .65);
    }
    [data-testid="stFormSubmitButton"] button,
    .stButton > button {
      min-height: 44px;
      border: 1px solid rgba(108, 233, 194, .28);
      border-radius: 11px;
      background: linear-gradient(135deg, #6ce9c2, #80d9dc);
      color: #07151b;
      font-weight: 750;
      transition: transform 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stFormSubmitButton"] button:hover,
    .stButton > button:hover {
      transform: translateY(-1px);
      box-shadow: 0 8px 22px rgba(69, 211, 176, .2);
    }
    button:focus-visible, input:focus-visible, [role="combobox"]:focus-visible {
      outline: 3px solid rgba(108, 233, 194, .55);
      outline-offset: 2px;
    }
    @media (max-width: 768px) {
      .block-container { padding: 1.4rem 1rem 2rem; }
      [data-testid="stMetric"] { min-height: auto; padding: 14px 16px; }
      [data-testid="stPlotlyChart"] { padding: 4px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; }
    }
    [data-testid="stMainBlockContainer"] { max-width:1280px; padding-top:5.5rem; }
    [data-testid="stMain"] h1 {
      font:400 clamp(43px,5.5vw,82px)/1.05 Georgia,serif;
      letter-spacing:-.05em; color:#e6fff3; padding-bottom:.35rem;
    }
    [data-testid="stMain"] h3 { font-family:Georgia,serif; font-weight:400; }
    [data-testid="stForm"] {
      padding:1.35rem; border-radius:14px; background:#09251f;
      border:1px solid #2b5a4f;
    }
    [data-testid="stFormSubmitButton"] button[kind="secondaryFormSubmit"] {
      color:#cfffea; background:transparent;
    }
    [data-testid="stMetricValue"] { font-size:clamp(19px,2vw,32px); }
    [data-testid="stMetricValue"] > div { white-space:normal; overflow-wrap:anywhere; }
    [data-testid="stCaptionContainer"] p, .stCaption p { color:#c6e4dc; }
    .windows { display:grid; gap:13px; margin:16px 0; max-width:1080px; }
    .windows div { display:flex; align-items:center; gap:4px; color:#bcdbd0; font:14px monospace; }
    .windows span { width:5.5em; flex:none; }
    .windows i, .windows b { height:18px; border-radius:3px; }
    .windows i { background:#328a72; }
    .windows b { background:#a2f7d6; width:14%; }
    @media(max-width:768px) {
      [data-testid="stMainBlockContainer"] { padding-top:4.5rem; }
      [data-testid="stForm"] { padding:1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Stock Price Predictor")
st.caption("Compare two models against the previous close. Historical results do not guarantee future performance.")


@st.cache_data(ttl=3600, show_spinner=False)
def load_history(symbol: str, selected_period: str) -> tuple[pd.DataFrame, datetime]:
    return fetch_daily_history(symbol, selected_period), datetime.now(timezone.utc)


with st.form("prediction_settings"):
    ticker_col, period_col, run_col, refresh_col = st.columns([1.45, 1, 1, 1.25], vertical_alignment="bottom")
    with ticker_col:
        ticker = st.text_input("Yahoo Finance ticker", value="RELIANCE.NS", help="Examples: RELIANCE.NS, TCS.NS, INFY.NS, AAPL")
    with period_col:
        period = st.selectbox("Historical data", HISTORICAL_PERIODS, index=2)
    with run_col:
        run_prediction = st.form_submit_button("Run prediction", type="primary", **stretch_options(st.form_submit_button))
    with refresh_col:
        refresh_data = st.form_submit_button("Refresh data and run", **stretch_options(st.form_submit_button))

st.caption("Use `.NS` for NSE listings or `.BO` for BSE listings. Daily data is cached for up to one hour.")

if refresh_data:
    load_history.clear()

if not run_prediction and not refresh_data:
    st.info("Choose a ticker and history period, then select **Run prediction**.")
    st.subheader("How the backtest works")
    st.write("Each round fits Linear Regression and Random Forest on earlier closes, then tests them against the next block of dates.")
    st.markdown(
        """
        <div class="windows" aria-hidden="true">
          <div><span>Round 1</span><i style="width:34%"></i><b></b></div>
          <div><span>Round 2</span><i style="width:48%"></i><b></b></div>
          <div><span>Round 3</span><i style="width:62%"></i><b></b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Illustration · Dark green shows training history. Mint marks the unseen test dates. Block widths are schematic.")
    st.write("The model with the lower mean absolute error is refitted on the full history for a one-session estimate. The previous close provides a baseline.")
    st.stop()

try:
    symbol = validate_ticker_symbol(ticker)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

try:
    with st.spinner(f"Downloading daily data and evaluating models for {symbol}…"):
        history, retrieved_at = load_history(symbol, period)
        close = history["Close"].astype(float)
        from predictor import evaluate_models, fit_and_predict_next

        evaluation = evaluate_models(close)
        best_name = evaluation.best_model_name
        next_prediction = fit_and_predict_next(close, best_name)
except ValueError as exc:
    st.error(str(exc))
    st.caption("Yahoo Finance data may be delayed, rate limited, or temporarily unavailable. Try another ticker or period, or retry later.")
    st.stop()
except Exception:
    logger.exception("Prediction workflow failed for %s", symbol)
    st.error("Model evaluation or forecasting failed unexpectedly. Please retry later.")
    st.stop()

latest_date = close.index[-1]
latest_close = float(close.iloc[-1])
change = next_prediction - latest_close
change_pct = (change / latest_close * 100.0) if latest_close else 0.0
best_mae = float(evaluation.metrics.loc[evaluation.metrics["Model"] == best_name, "MAE"].iloc[0])
baseline_mae = float(
    evaluation.metrics.loc[evaluation.metrics["Model"] == "Previous Close Baseline", "MAE"].iloc[0]
)
test_start = evaluation.test_predictions.index[0]
test_end = evaluation.test_predictions.index[-1]
test_sample_size = len(evaluation.test_predictions)

st.success("Daily market data loaded; walk-forward evaluation and forecast completed.")
metric_cols = st.columns(4)
metric_cols[0].metric("Latest completed close", f"{latest_close:,.2f}", help=f"Data date: {latest_date:%d %b %Y}")
metric_cols[1].metric("Forecast: next session", f"{next_prediction:,.2f}", f"{change:+,.2f} ({change_pct:+.2f}%)")
metric_cols[2].metric("Selected ML model", best_name)
metric_cols[3].metric("Walk-forward MAE", f"{best_mae:,.2f}", help="Average absolute error across the expanding chronological test windows. Lower is better.")

st.caption(
    f"Ticker: {symbol} • Daily data through {latest_date:%d %b %Y} • Retrieved {retrieved_at:%Y-%m-%d %H:%M UTC} "
    f"(cached up to 1 hour) • Walk-forward test: {test_start:%d %b %Y} to {test_end:%d %b %Y} "
    f"({test_sample_size} observations) • Forecast is for the next trading session, not a calendar-day guarantee."
)
if best_mae < baseline_mae:
    st.info(f"{best_name} had lower MAE than the previous-close baseline by {baseline_mae - best_mae:,.2f} on this test period. A single evaluation does not establish repeatable predictive value.")
else:
    st.warning(f"{best_name} did not outperform the previous-close baseline on MAE for this test period.")

left, right = st.columns([1.55, 1])
with left:
    st.subheader("Historical adjusted closing price")
    import plotly.graph_objects as go

    fig_history = go.Figure()
    fig_history.add_trace(go.Scatter(x=close.index, y=close.values, mode="lines", name="Adjusted close", line=dict(color="#70edbb", width=2), fill="tozeroy", fillcolor="rgba(112,237,187,.09)"))
    fig_history.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=15, b=10), xaxis_title="Date", yaxis_title="Price", hovermode="x unified")
    st.plotly_chart(fig_history, **stretch_options(st.plotly_chart))

with right:
    st.subheader("Model comparison")
    metric_display = evaluation.metrics.copy()
    for col in ("MAE", "RMSE", "R²", "Directional Accuracy (%)"):
        metric_display[col] = metric_display[col].map(lambda x: f"{x:,.3f}" if pd.notna(x) else "N/A")
    st.dataframe(metric_display, hide_index=True, **stretch_options(st.dataframe))
    st.caption(f"Chronological test segment starts {evaluation.split_date:%d %b %Y}. Lower MAE/RMSE is better; R² can be negative.")

st.subheader("Actual vs predicted values on the walk-forward test")
test = evaluation.test_predictions.tail(150)
fig_test = go.Figure()
fig_test.add_trace(go.Scatter(x=test.index, y=test["Actual"], mode="lines", name="Actual", line=dict(color="#70edbb")))
fig_test.add_trace(go.Scatter(x=test.index, y=test[best_name], mode="lines", name=f"Predicted — {best_name}", line=dict(color="#82baff", dash="dot")))
fig_test.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=15, b=10), xaxis_title="Date", yaxis_title="Price", hovermode="x unified")
st.plotly_chart(fig_test, **stretch_options(st.plotly_chart))

download_forecast(symbol, evaluation.test_predictions)

with st.expander("How to interpret this result"):
    st.markdown(
        """**MAE** is the average absolute price error on the test dates; it is expressed in the ticker's quoted currency. **RMSE** penalizes larger errors more strongly. **R²** measures fit relative to a constant-mean baseline and can be negative. **Directional accuracy** measures how often the model correctly anticipated whether the close rose or fell versus the previous close.

        The evaluation uses three expanding chronological windows: each model is retrained using earlier rows before the next window. Features for each test day use only prices already observable by that day. The final forecast model is retrained using the full available history. This is a simple baseline, not a professional trading system."""
    )
st.warning("This project is for education only, not a buy/sell signal. It ignores news, results, valuation, liquidity, corporate events, transaction costs, and regime changes. Forecasts can be wrong; do not trade solely on this output.")
st.caption("Data source: Yahoo Finance via yfinance. Current-session daily bars are omitted until the regular session ends; data is not a guaranteed real-time exchange feed. Review the provider's terms before using downloaded data beyond personal research.")
