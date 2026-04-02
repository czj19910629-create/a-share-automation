from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ["code", "name", "trade_date", "close", "high", "amount"]


def build_universe(hs300_df: pd.DataFrame, csi500_df: pd.DataFrame) -> list[str]:
    merged = pd.concat([hs300_df[["code"]], csi500_df[["code"]]], ignore_index=True)
    merged = merged.drop_duplicates(subset=["code"])
    return merged["code"].tolist()


def load_latest_stock_daily(trade_root: Path) -> pd.DataFrame:
    data_dir = trade_root / "stock-trading-data-daily"
    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)
    latest = csv_files[-1]
    df = pd.read_csv(latest)
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            df[col] = None
    return df[REQUIRED_COLUMNS]
