# Security Policy

## Reporting a Vulnerability

If you discover a security issue in **Stock Price Predictor**, please report it privately through GitHub Security Advisories (**Security -> Advisories -> Report a vulnerability**) rather than opening a public issue.

## Security Practices Implemented

- **Strict ticker & period validation (`market_data.py`):** All user ticker inputs are validated against `validate_ticker_symbol` (`^[A-Z0-9^][A-Z0-9.^=_-]{0,19}$`) and an allowlist of supported history periods before invoking `yfinance`.
- **Sanitized error messages:** Upstream provider exceptions are logged cleanly without echoing sensitive request details to UI banners (`tests/test_market_data.py::test_fetch_daily_history_sanitizes_provider_failures`).
- **Automated dependency & static audits:** CI runs `pip-audit -r requirements.txt` alongside CodeQL scanning for Python and GitHub Actions.
- **Strict Content Security Policy (GitHub Pages showcase):** `index.html` disallows inline script execution (`script-src 'self'`, `object-src 'none'`).
