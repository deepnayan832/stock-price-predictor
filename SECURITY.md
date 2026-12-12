# Security Policy

## Reporting a Vulnerability
If you discover a security vulnerability in **Stock Price Predictor**, please report it responsibly by opening a private security advisory on GitHub rather than posting exploit details in a public issue.

## Security Design Notes
- Ticker inputs are strictly validated via `validate_ticker_symbol()` before querying Yahoo Finance.
- The GitHub Pages showcase enforces a strict `script-src 'self'` Content Security Policy with no inline JavaScript.
- This project is strictly for educational analysis and does not store user credentials or execute trades.
