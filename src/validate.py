import pandas as pd

LEDGER_COLS = {"ref", "date", "type", "vat_code", "net", "vat", "gross"}
REPORT_COLS = {"ref", "date", "type", "gross"}


class DataError(ValueError):
    pass


def check_ledger(df: pd.DataFrame) -> pd.DataFrame:
    miss = LEDGER_COLS - set(df.columns)
    if miss:
        raise DataError(f"Ledger is missing columns: {sorted(miss)}")
    if df.ref.duplicated().any():
        raise DataError(f"Duplicate ledger refs: {df.ref[df.ref.duplicated()].tolist()[:5]}")
    bad = (df.net + df.vat - df.gross).abs() > 0.01
    if bad.any():
        raise DataError(f"{bad.sum()} ledger rows where net + VAT ≠ gross")
    return df


def check_report(df: pd.DataFrame) -> pd.DataFrame:
    miss = REPORT_COLS - set(df.columns)
    if miss:
        raise DataError(f"Report is missing columns: {sorted(miss)}")
    return df
