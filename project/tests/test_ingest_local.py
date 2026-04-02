from pathlib import Path

import pandas as pd

from src.ingest_local import build_universe, load_latest_stock_daily


def test_build_universe_merge_and_drop_duplicates():
    hs300 = pd.DataFrame({"code": ["000001.SZ", "000002.SZ"]})
    csi500 = pd.DataFrame({"code": ["000002.SZ", "000003.SZ"]})
    universe = build_universe(hs300, csi500)
    assert universe == ["000001.SZ", "000002.SZ", "000003.SZ"]


def test_load_latest_stock_daily_reads_csv(tmp_path: Path):
    data_dir = tmp_path / "stock-trading-data-daily"
    data_dir.mkdir(parents=True)
    f = data_dir / "daily.csv"
    pd.DataFrame([
        {
            "code": "000001.SZ",
            "name": "平安银行",
            "trade_date": "2026-04-03",
            "close": 10.1,
            "high": 10.5,
            "amount": 123456,
        }
    ]).to_csv(f, index=False)

    out = load_latest_stock_daily(tmp_path)
    assert set(["code", "name", "trade_date", "close", "high", "amount"]).issubset(out.columns)
    assert out.iloc[0]["code"] == "000001.SZ"
