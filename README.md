# Stock Price Predictor

**Educational machine-learning stock price forecasting**

A beginner-friendly Python project that downloads daily historical stock prices, compares Linear Regression with Random Forest, evaluates the models on later dates using expanding chronological windows, and forecasts the next trading session. Built with Streamlit, scikit-learn, pandas, and yfinance.

> **Important:** This is an educational baseline, not a reliable trading signal. Stock prices are noisy; past performance and model metrics do not guarantee future results.

<p align="center">
  <a href="https://stock-price-predictor-jkqbqgjjy8emsxw4vkhtta.streamlit.app/" target="_blank">
    <img src="https://img.shields.io/badge/Live_App-Streamlit-10b981?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live App" />
  </a>
  <a href="https://github.com/deepnayan832/stock-price-predictor/actions/workflows/tests.yml" target="_blank">
    <img src="https://github.com/deepnayan832/stock-price-predictor/actions/workflows/tests.yml/badge.svg" alt="CI Status" />
  </a>
  <a href="https://github.com/deepnayan832/stock-price-predictor/actions/workflows/codeql.yml" target="_blank">
    <img src="https://img.shields.io/badge/CodeQL-Enabled-181717?style=for-the-badge&logo=github" alt="CodeQL" />
  </a>
  <a href="LICENSE" target="_blank">
    <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge" alt="License" />
  </a>
</p>

<p align="center">
  <a href="https://deepnayan832.github.io/stock-price-predictor/" target="_blank">
    <img src="https://img.shields.io/badge/Homepage-GitHub_Pages-181717?style=for-the-badge&logo=github" alt="Homepage" />
  </a>
</p>

---

## Results and exports

The CSV download includes every walk-forward test date, actual prices, model outputs and the previous-close baseline. Downloading reruns only the export widget, keeping the forecast visible.

The 2D and 3D tabs show the latest 150 test sessions at most. The 3D tab also includes a table with exact values. The separate GitHub Pages preview uses simulated data.

## What the app does

Stock Price Predictor is an educational forecasting demo, not a trading system. It:

- Downloads historical adjusted daily closing prices from Yahoo Finance via `yfinance`
- Lets you choose a ticker (e.g. `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `AAPL`) and a lookback period
- Builds supervised features from prior closes only: lags (1, 2, 3, 5, 10, 20 sessions), rolling means/stds, and momentum
- Trains and compares **Linear Regression** vs **Random Forest** against a naive previous-close baseline
- Evaluates across **three expanding chronological windows** — no random shuffling, no look-ahead bias
- Reports MAE, RMSE, R², and directional accuracy, including the baseline for comparison
- Selects the lower-MAE machine-learning model, refits it on all available history, and estimates the next trading session
- Renders an actual-vs-predicted chart on the walk-forward test set
- Caches fetched data for up to one hour, with a manual refresh action

## Features

| Feature | Description |
|---|---|
| **Historical data** | Daily adjusted close from Yahoo Finance (`yfinance`) |
| **Configurable UI** | Streamlit sidebar: ticker, history period, run/refresh actions |
| **Feature engineering** | Lagged closes, rolling averages/stds, momentum — using only information available before each target day |
| **Two models** | Linear Regression and Random Forest (300 trees, min leaf 3) |
| **Walk-forward evaluation** | Three expanding chronological test windows; no random train/test split |
| **Metrics** | MAE, RMSE, R², directional accuracy, plus a previous-close baseline |
| **Next-session forecast** | Point estimate for the next trading session |
| **Charts** | Historical price line chart and actual-vs-predicted test chart (Plotly) |
| **Safe CSV export** | Export walk-forward test predictions to CSV with CWE-1236 formula-injection protection (`safe_csv_cell`) |
| **3D Showcase** | Interactive 3D Volatility Horizon canvas with keyboard rotation, Pause/Resume & Reset controls, and strict `script-src 'self'` CSP |
| **Caching** | One-hour cache expiry; manual refresh to bypass cache |
| **Tests** | Unit & Streamlit AppTest suite for feature construction, model workflow, CSV safety & showcase CSP |

## Deploy or update the interactive app online

1. Open the [one-click Streamlit deployment link](https://share.streamlit.io/deploy?repository=deepnayan832%2Fstock-price-predictor&branch=main&mainModule=app.py).
2. Sign in to Streamlit Community Cloud with GitHub and authorize access to this public repository.
3. Confirm repository `deepnayan832/stock-price-predictor`, branch `main`, and main file `app.py`.
4. Select Python 3.12, click **Deploy**, and wait for the app to start.
5. Open the generated Streamlit URL and verify a real ticker fetch, evaluation table, and forecast.

The app retrieves completed daily adjusted history from Yahoo Finance via `yfinance`, caches it for up to one hour, and offers a manual refresh. Current-session daily bars are excluded until the regular trading session ends. This is not a guaranteed real-time exchange feed or a profitable-trading guarantee.

Streamlit Community Cloud deployment is documented in the [official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Install & run locally

Requirements: Python 3.11 or 3.12 (both tested in GitHub Actions), internet connection to download data.

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run the dashboard:

```powershell
python -m streamlit run app.py
```

Enter a Yahoo Finance ticker such as `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `AAPL`, choose a historical period, then select **Run prediction**.

## Run tests

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

## How the model works

For each target trading day, the feature row is constructed from previous known daily closes only:

- **Lags:** closes from 1, 2, 3, 5, 10, and 20 sessions earlier
- **Rolling statistics:** means and standard deviations over 5, 10, and 20 sessions
- **Momentum:** measured from the last known close, never from the target day

The target is the close on the next day. Data is sorted by date and evaluated across three expanding windows without shuffling — a rolling one-step-ahead walk-forward test. The model with the lower aggregate out-of-window MAE is selected, then refit on all available observations for the next-session forecast.

## Interpreting metrics

| Metric | Meaning |
|---|---|
| **MAE** | Average absolute error, in the ticker's price currency. Lower is better. |
| **RMSE** | Gives greater weight to large errors. Lower is better. |
| **R²** | Relative fit score; can be negative when predictions are worse than a constant-mean baseline. |
| **Directional accuracy** | Percentage of test dates where the model correctly anticipated up/down versus the previous close. |

Compare against the previous-close baseline before claiming predictive value. A single walk-forward evaluation does not establish repeatable predictive value. A serious trading system also needs evaluation across market regimes, transaction costs, slippage, survivorship-bias controls, and risk management.

## Project structure

```text
stock-price-predictor/
├── app.py                   # Streamlit UI: data fetch, model run, charts, forecast
├── market_data.py           # Yahoo Finance fetch, ticker validation, caching
├── predictor.py             # Feature engineering, model evaluation, next-session forecast
├── requirements.txt         # Runtime dependencies
├── requirements-dev.txt     # Test dependencies (pytest)
├── pytest.ini               # Pytest configuration
├── tests/
│   ├── test_app.py          # App-level tests
│   ├── test_market_data.py  # Market data fetch and validation tests
│   └── test_predictor.py    # Feature construction and model workflow tests
├── .streamlit/config.toml   # Streamlit theme configuration
├── index.html               # Static GitHub Pages homepage (strict CSP, SEO, responsive)
├── stock-3d-scene.js        # Interactive 3D volatility horizon & card tilt controls
├── favicon.svg / robots.txt / sitemap.xml
├── SECURITY.md              # Security controls & vulnerability reporting policy
├── .nojekyll                # Bypass Jekyll processing on GitHub Pages
├── .gitignore               # Git ignore rules
├── CONTRIBUTING.md          # Contribution guidelines
├── LICENSE                  # MIT License
├── README.md
└── .github/workflows/
    ├── tests.yml            # CI: unit tests on Python 3.11/3.12
    └── pages.yml            # GitHub Pages deployment for static homepage
```

## Data & limitations

The project uses `yfinance`, an open-source interface to Yahoo Finance data. It is intended for personal/research use; review Yahoo Finance terms and your local rules before broader use. Data can be missing, delayed, adjusted, or temporarily unavailable.

The model excludes news, fundamentals, macroeconomic variables, dividends as a separate signal, and transaction costs. This is a simple educational baseline, not a professional trading system.

## Continuous integration

GitHub Actions runs the unit tests on pushes, pull requests, and manual workflow dispatches for Python 3.11 and 3.12. Run the same tests locally with `python -m pytest -q`.

## License

Released under the [MIT License](LICENSE).
