# Security Policy

## Scope & Data Integrity

**Stock Price Predictor** is an educational forecasting demo with zero authentication tokens, zero hardcoded credentials, and zero server database writes:
- Daily adjusted close prices are downloaded read-only via `yfinance` and validated strictly with `validate_ticker_symbol` (`^[A-Z0-9^][A-Z0-9.^=_-]{0,19}\Z`) and positive finite close checks before feature construction.
- The walk-forward pipeline strictly shifts features prior to each target day to prevent look-ahead leakage.

## Hardening Controls

- **CSV Formula Injection Protection (`CWE-1236`):** `safe_csv_cell()` neutralizes leading formula prefixes (`=`, `+`, `-`, `@`, tab, CR) on text fields inside walk-forward CSV downloads (`format_walk_forward_csv`).
- **Strict Content Security Policy (`index.html`):** Static showcase restricts scripts to `'self'`, eliminates inline scripts, sets `object-src 'none'`, and disables unsafe embeds.
- **Automated Verification:** Unit & AppTest suite runs via `python -m pytest -q` across CI and local verification.

## Reporting a Vulnerability

If you spot a security or correctness issue, please report it privately via GitHub Security Advisories on `deepnayan832/stock-price-predictor`.
