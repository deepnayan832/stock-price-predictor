# Stock Price Predictor

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://stock-price-predictor-jkqbqgjjy8emsxw4vkhtta.streamlit.app/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Educational time-series stock forecasting app comparing Linear Regression, Random Forest, and a previous-close baseline** — [Live Streamlit App](https://stock-price-predictor-jkqbqgjjy8emsxw4vkhtta.streamlit.app/)

## Architecture

```mermaid
flowchart LR
  Input["Ticker & Period Input<br/>app.py (Streamlit)"] --> Validate["Allowlist Ticker Validator<br/>market_data.py"]
  Validate --> Fetch["Daily OHLCV Fetcher<br/>yfinance (1h cache, completed bars only)"]
  Fetch --> Features["Shifted Lag Features<br/>predictor.py (zero target leakage)"]
  Features --> Eval["Expanding Walk-Forward Evaluation<br/>Linear Regression vs Random Forest vs Baseline"]
  Eval --> Charts["Plotly Charts + CSV Export<br/>app.py"]
```

## Key Features

- **Leak-Free Feature Engineering (`predictor.py`):** Shifts all lagged closing prices, returns, and rolling indicators strictly prior to the target day.
- **Expanding Chronological Validation:** Evaluates Linear Regression, Random Forest, and a Previous-Close Baseline across expanding chronological windows without random shuffling.
- **Interactive Plotly Dashboard & CSV Export (`app.py`):** Inspect historical closing prices, model comparison metrics (MAE, RMSE, R², Directional Accuracy), actual-vs-predicted curves, and download walk-forward predictions as CSV.
- **Strict Ticker Validation (`market_data.py`):** Validates Yahoo Finance ticker syntax (including NSE `.NS`, BSE `.BO`, indices `^NSEI`, and FX pairs) before invoking the upstream data provider.

## Local Development & Verification

```bash
git clone https://github.com/deepnayan832/stock-price-predictor.git
cd stock-price-predictor
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
streamlit run app.py
```

## Disclaimer & License

- **Educational use only:** This project is not financial advice or a trading signal.
- See [`SECURITY.md`](SECURITY.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
