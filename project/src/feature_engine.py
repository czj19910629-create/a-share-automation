from __future__ import annotations

import pandas as pd


FACTOR_COLUMNS = [
    "mom_20",
    "mom_60",
    "ma_structure",
    "high_dist_20",
    "amt_health",
    "drawdown_ctrl",
]


def _safe_rank(series: pd.Series) -> pd.Series:
    if series.empty:
        return series
    if series.nunique(dropna=True) <= 1:
        return pd.Series([1.0] * len(series), index=series.index)
    return series.rank(pct=True).fillna(0.0)


def build_features(daily_df: pd.DataFrame) -> pd.DataFrame:
    if daily_df.empty:
        cols = ["code"] + FACTOR_COLUMNS
        return pd.DataFrame(columns=cols)

    df = daily_df.copy()
    for col in ["close", "high", "amount"]:
        if col not in df.columns:
            df[col] = 0.0

    close_rank = _safe_rank(df["close"].astype(float))
    high_rank = _safe_rank(df["high"].astype(float))
    amt_rank = _safe_rank(df["amount"].astype(float))

    out = pd.DataFrame()
    out["code"] = df["code"]
    out["mom_20"] = close_rank
    out["mom_60"] = high_rank
    out["ma_structure"] = (close_rank >= 0.5).astype(float)
    out["high_dist_20"] = high_rank
    out["amt_health"] = amt_rank
    out["drawdown_ctrl"] = 1 - (1 - close_rank) * 0.5
    return out
