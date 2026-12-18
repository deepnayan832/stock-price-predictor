"""Spreadsheet-safe exports for walk-forward evaluations."""
import pandas as pd

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def safe_csv_cell(value: object) -> object:
    """Neutralize spreadsheet formula-injection prefixes (CWE-1236) on text cells while keeping numbers intact."""
    if value is None or isinstance(value, (bool, int, float)):
        return value
    text = str(value)
    if text.startswith(("\t", "\r", "\n")) or text.lstrip().startswith(_CSV_FORMULA_PREFIXES):
        return "'" + text
    return text


def format_walk_forward_csv(predictions: pd.DataFrame) -> str:
    """Serialize walk-forward predictions with ISO date index and neutralized text headers/cells."""
    export_df = predictions.copy()
    export_df.insert(0, "Date", export_df.index.strftime("%Y-%m-%d"))
    sanitized = export_df.map(safe_csv_cell)
    sanitized.columns = [safe_csv_cell(col) for col in export_df.columns]
    return sanitized.to_csv(index=False)
