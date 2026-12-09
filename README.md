# Stock Price Predictor

[![Python 3.11 | 3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.42%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6%2B-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An educational Python & Streamlit application that downloads completed daily historical stock prices via `yfinance`, builds leak-free lagged and rolling technical features, evaluates **Linear Regression** and **Random Forest** across three expanding chronological windows against a **Previous Close Baseline**, and forecasts the next trading session.

> **Disclaimer:** This is an educational baseline for studying chronological time-series validation, not financial advice or a live trading signal.

---

## Project Links

- **Live interactive app (Streamlit Community Cloud):** [stock-price-predictor-jkqbqgjjy8emsxw4vkhtta.streamlit.app](https://stock-price-predictor-jkqbqgjjy8emsxw4vkhtta.streamlit.app/)
- **Static showcase homepage (GitHub Pages):** [deepnayan832.github.io/stock-price-predictor](https://deepnayan832.github.io/stock-price-predictor/)
- **One-click Streamlit deployment:** [Deploy on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=deepnayan832%2Fstock-price-predictor&branch=main&mainModule=app.py)

---

## Pipeline Architecture

```mermaid
flowchart LR
  Input["Ticker & Period Input<br/>validate_ticker_symbol"] --> Fetch["market_data.py<br/>yfinance daily adjusted closes<br/>(omits unfinished session)"]
  Fetch --> Clean["clean_close_series<br/>Finite & > 0 filter, sorted dates"]
  Clean --> Features["build_supervised_data<br/>Lags (1..20), rolling mean/std, momentum"]
  Features --> Eval["evaluate_models<br/>3 expanding chronological windows"]
  Eval --> Compare["MAE / RMSE / R² / Directional Accuracy<br/>vs Previous Close Baseline"]
  Compare --> Refit["fit_and_predict_next<br/>Refit lowest-MAE ML model"]
  Refit --> UI["Streamlit Dashboard + Plotly Charts<br/>+ CSV Walk-Forward Export"]
```

---

## Key Features

- **Strict Input & Session Hygiene (`market_data.py`):** Validates Yahoo Finance symbols (`RELIANCE.NS`, `TCS.NS`, `AAPL`, `^NSEI`, `EURUSD=X`) and allowed lookback ranges before querying `yfinance`, excludes incomplete current-session daily bars until market close, and sanitizes upstream error messages.
- **Zero Look-Ahead Feature Engineering (`predictor.py`):** Uses only prior completed daily closes (`lag_1`, `lag_2`, `lag_3`, `lag_5`, `lag_10`, `lag_20`, rolling means/standard deviations, and 5/10/20-session momentum).
- **Expanding Walk-Forward Evaluation:** Retrains models strictly in chronological order across three expanding test segments (never random train/test splits) and benchmarks against a naive Previous Close Baseline.
- **Interactive Streamlit UI + CSV Export (`app.py`):** Displays 1-hour cached retrieval timestamps with manual cache refresh, Plotly historical and actual-vs-predicted charts, metric comparison table (`MAE`, `RMSE`, `R²`, `Directional Accuracy (%)`), and downloadable CSV predictions.

---

## Installation & Local Usage

### 1. Prerequisites
- Python **3.11** or **3.12+**

### 2. Setup (Windows PowerShell)

```powershell
git clone https://github.com/deepnayan832/stock-price-predictor.git
cd stock-price-predictor
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Run the Streamlit Dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Example tickers: `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `AAPL`, `^NSEI`.

---

## Testing & Verification

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m pip check
```

- **Verified local test suite (`pytest`):** **31 / 31 tests passing** across `tests/test_app.py`, `tests/test_market_data.py`, and `tests/test_predictor.py` (including Streamlit `AppTest` smoke, invalid-ticker rejection, chronological non-leakage verification, current-session filtering, sanitized error handling, and CSV download presence).

---

## Interpreting Metrics & Limitations

- **MAE:** Mean Absolute Error in the ticker's quoted currency (lower is better).
- **RMSE:** Root Mean Squared Error, penalizing larger misses more heavily (lower is better).
- **R²:** Variance fit score relative to a constant-mean baseline (can be negative).
- **Directional Accuracy (%):** Share of out-of-sample sessions where predicted direction matches actual close movement relative to the prior close.

This baseline omits fundamentals, earnings, news, transaction costs, slippage, survivorship bias, and market regime shifts.

---

## Project Structure

```text
stock-price-predictor/
├── .github/
│   ├── workflows/            # tests.yml (pytest + pip-audit), codeql.yml, pages.yml
│   ├── ISSUE_TEMPLATE/       # Bug report & feature request templates
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml        # Automated pip & GitHub Actions dependency updates
├── .streamlit/config.toml    # Dark theme & disabled telemetry
├── tests/
│   ├── test_app.py           # Streamlit AppTest integration tests
│   ├── test_market_data.py   # Ticker validation, session guard & error tests
│   └── test_predictor.py     # Feature non-leakage & walk-forward evaluation tests
├── app.py                    # Streamlit dashboard UI & CSV export
├── market_data.py            # Input validation & yfinance normalization
├── predictor.py              # Feature engineering, expanding walk-forward & baseline
├── index.html                # GitHub Pages showcase with CSP & accessible toggles
├── stock-3d-scene.js         # Canvas 3D horizon animation (prefers-reduced-motion aware)
├── requirements.txt
├── requirements-dev.txt
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

---

## Contributing & License

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md).  
Released under the [MIT License](LICENSE).
