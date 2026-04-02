from pathlib import Path

import pandas as pd

from src.reporter_candidate import write_candidate_outputs


def test_write_candidate_outputs_generates_three_files(tmp_path: Path):
    df = pd.DataFrame([
        {
            "code": "000001.SZ",
            "name": "平安银行",
            "score": 88.1,
            "risk_tags": "none",
            "core_factors": "mom_20,mom_60,ma_structure",
        }
    ])
    out = write_candidate_outputs(
        df,
        "2026-04-03",
        {"dxy": {"value": 103.2, "fallback": False}},
        tmp_path,
    )
    assert (tmp_path / out["md"]).exists()
    assert (tmp_path / out["csv"]).exists()
    assert (tmp_path / out["json"]).exists()
