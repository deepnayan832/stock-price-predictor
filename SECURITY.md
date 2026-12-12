# Security Policy

## Reporting a Vulnerability

If you find a security issue in **Stock Price Predictor**, please report it privately via **GitHub Security Advisories** (`Security -> Advisories -> Report a vulnerability`) rather than opening a public issue.

## Security Architecture

- **Zero API keys or credentials:** Fetches public historical daily OHLCV data via `yfinance` without storing user secrets or accounts.
- **Strict input validation (`market_data.py`):** Ticker symbols are validated against a strict allowlist regex and maximum length before any provider call is made, rejecting path traversal, shell metacharacters, and malformed symbols.
- **Sanitized error reporting:** Provider errors are logged server-side and surfaced to users as sanitized messages without leaking stack traces.
- **Automated scanning:** GitHub Actions runs `pytest` across Python 3.11 and 3.12 and CodeQL static analysis.
