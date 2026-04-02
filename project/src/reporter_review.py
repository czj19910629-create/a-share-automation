from __future__ import annotations

import json
from pathlib import Path


def _review_names(trade_date: str) -> dict[str, str]:
    return {
        "md": f"reviews/review_{trade_date}.md",
        "json": f"reviews/review_{trade_date}.json",
    }


def write_review_outputs(review_dict: dict, trade_date: str, output_root: Path) -> dict[str, str]:
    names = _review_names(trade_date)
    (output_root / "reviews").mkdir(parents=True, exist_ok=True)

    md_path = output_root / names["md"]
    json_path = output_root / names["json"]

    lines = [f"# 收盘复盘 {trade_date}"]
    for k, v in review_dict.items():
        lines.append(f"## {k}")
        lines.append(str(v))
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    json_path.write_text(json.dumps(review_dict, ensure_ascii=False, indent=2), encoding="utf-8")
    return names
