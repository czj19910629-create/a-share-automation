from __future__ import annotations

import pandas as pd


DEFAULT_FACTORS = [
    "mom_20",
    "mom_60",
    "ma_structure",
    "high_dist_20",
    "amt_health",
    "drawdown_ctrl",
]


def score_and_rank(feature_df: pd.DataFrame, top_n: int, weights: dict[str, float]) -> pd.DataFrame:
    if feature_df.empty:
        return pd.DataFrame(columns=["code", "score"] + DEFAULT_FACTORS)

    df = feature_df.copy()
    weighted = 0.0
    for factor in DEFAULT_FACTORS:
        df[factor] = df.get(factor, 0).astype(float)
        weighted += df[factor] * float(weights.get(factor, 0.0))

    min_v = float(weighted.min())
    max_v = float(weighted.max())
    if max_v == min_v:
        score = pd.Series([100.0] * len(df), index=df.index)
    else:
        score = ((weighted - min_v) / (max_v - min_v)) * 100

    df["score"] = score.round(2)
    df = df.sort_values(by=["score", "code"], ascending=[False, True])
    return df.head(top_n).reset_index(drop=True)
