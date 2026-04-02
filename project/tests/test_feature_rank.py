import pandas as pd

from src.feature_engine import build_features
from src.ranker import score_and_rank


def test_score_and_rank_returns_top_n_sorted():
    df = pd.DataFrame([
        {
            "code": "A",
            "trade_date": "2026-04-03",
            "close": 100,
            "high": 101,
            "amount": 1000,
        },
        {
            "code": "B",
            "trade_date": "2026-04-03",
            "close": 90,
            "high": 95,
            "amount": 800,
        },
    ])
    feat = build_features(df)
    out = score_and_rank(
        feat,
        top_n=1,
        weights={
            "mom_20": 0.30,
            "mom_60": 0.25,
            "ma_structure": 0.20,
            "high_dist_20": 0.10,
            "amt_health": 0.10,
            "drawdown_ctrl": 0.05,
        },
    )
    assert list(out["code"]) == ["A"]
    assert 0 <= out.iloc[0]["score"] <= 100
