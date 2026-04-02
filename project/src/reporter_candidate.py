from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def _candidate_names(trade_date: str) -> dict[str, str]:
	return {
		"md": f"candidates/candidate_{trade_date}.md",
		"csv": f"candidates/candidate_{trade_date}.csv",
		"json": f"candidates/candidate_{trade_date}.json",
	}


def write_candidate_outputs(
	top_df: pd.DataFrame,
	trade_date: str,
	macro_snapshot: dict,
	output_root: Path,
) -> dict[str, str]:
	names = _candidate_names(trade_date)
	(output_root / "candidates").mkdir(parents=True, exist_ok=True)

	md_path = output_root / names["md"]
	csv_path = output_root / names["csv"]
	json_path = output_root / names["json"]

	fallback_items = [
		k for k, v in macro_snapshot.items() if isinstance(v, dict) and v.get("fallback")
	]
	header = [
		f"# Top10 候选清单 {trade_date}",
		"",
		f"fallback_items: {', '.join(fallback_items) if fallback_items else 'none'}",
		"",
	]

	if top_df.empty:
		md_table = "_no candidates_"
	else:
		cols = list(top_df.columns)
		header_row = "| " + " | ".join(cols) + " |"
		sep_row = "| " + " | ".join(["---"] * len(cols)) + " |"
		data_rows = [
			"| " + " | ".join(str(row[c]) for c in cols) + " |"
			for _, row in top_df.iterrows()
		]
		md_table = "\n".join([header_row, sep_row, *data_rows])

	md_path.write_text("\n".join(header) + md_table + "\n", encoding="utf-8")
	top_df.to_csv(csv_path, index=False)

	payload = {
		"trade_date": trade_date,
		"macro_snapshot": macro_snapshot,
		"records": top_df.to_dict(orient="records"),
	}
	json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
	return names
