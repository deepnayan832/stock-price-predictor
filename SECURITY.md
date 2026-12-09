# Security Policy

## Supported versions

The `main` branch is the supported version; there are no tagged releases yet.

## Reporting a vulnerability

Report suspected vulnerabilities privately through
[GitHub's private vulnerability reporting](https://github.com/deepnayan832/stock-price-predictor/security/advisories/new).

Do not open a public issue for a security problem. This is a
single-maintainer project, so expect a best-effort response.

## What this app touches

- **No credentials.** The app needs no API key: `market_data.py` reads quotes
  through `yfinance`, which is keyless. There is no secret to configure, so
  there is no secret that could leak from this repository.
- **No user data.** There are no accounts, no uploads and no file writes. The
  Streamlit page holds everything in session memory and nothing is persisted.
- **One outbound destination.** Requests go to Yahoo Finance via `yfinance`;
  responses are cached in memory for one hour (`@st.cache_data(ttl=3600)`).
- **Usage statistics off.** `.streamlit/config.toml` sets
  `gatherUsageStats = false`, so Streamlit does not collect telemetry about
  visitors.

## If you deploy your own copy

The app is published on Streamlit Community Cloud, which serves it over HTTPS
and provides no shared state between visitors. If you self-host it, note that
the app has **no authentication** — anyone who can reach the port can use it.
Put it behind a proxy that adds authentication before exposing it to a
network, and keep the dependency set current, since `yfinance` and `pandas`
both parse data fetched from a third party.

## Not a financial advisory tool

Model output is an educational forecast on historical prices, not investment
advice. Problems with prediction accuracy are correctness bugs rather than
security issues, so report them as normal issues with the ticker and inputs
that reproduced the result.
