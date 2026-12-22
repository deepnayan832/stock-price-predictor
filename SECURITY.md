# Security Policy

## Scope & Data Integrity

**Stock Price Predictor** is an educational forecasting demo with zero authentication tokens, zero hardcoded credentials, and zero server database writes:
- Daily adjusted close prices are downloaded read-only via `yfinance` and validated strictly with `validate_ticker_symbol` (`^[A-Z0-9^][A-Z0-9.^=_-]{0,19}\Z`) and positive finite close checks before feature construction.
- The walk-forward pipeline strictly shifts features prior to each target day to prevent look-ahead leakage.

## Hardening Controls

- **CSV Formula Injection Protection (`CWE-1236`):** `safe_csv_cell()` neutralizes leading formula prefixes (`=`, `+`, `-`, `@`, tab, CR) even after leading whitespace in text fields and headers inside walk-forward CSV downloads (`format_walk_forward_csv`).
- **Strict Content Security Policy (`index.html`):** Static showcase restricts scripts to `'self'`, eliminates inline scripts, sets `object-src 'none'`, and disables unsafe embeds.
- **Automated Verification:** Unit & AppTest suite runs via `python -m pytest -q` across CI and local verification.

## Supported versions

Security fixes target `main`.

## Reporting a vulnerability

Report suspected vulnerabilities privately through
[GitHub's private vulnerability reporting](https://github.com/deepnayan832/stock-price-predictor/security/advisories/new).

Do not open a public issue for a security problem. This is a
single-maintainer project, so expect a best-effort response.

## Hosting and market data

The dashboard uses `yfinance` without API keys. Market data can be cached across sessions. The application has no built-in login. If self-hosting, use an authenticated proxy to restrict access and keep dependencies current.

## Not a financial advisory tool

Model output is an educational forecast on historical prices, not investment
advice. Problems with prediction accuracy are correctness bugs rather than
security issues, so report them as normal issues with the ticker and inputs
that reproduced the result.
