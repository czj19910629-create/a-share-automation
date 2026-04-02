from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from src.common import append_jsonl, is_trade_day, load_config, new_run_id, now_ts, setup_dirs
from src.feature_engine import build_features
from src.ingest_local import build_universe, load_latest_stock_daily
from src.ingest_macro import get_macro_snapshot
from src.publisher_feishu import build_message, publish
from src.ranker import score_and_rank
from src.reporter_candidate import write_candidate_outputs
from src.reporter_review import write_review_outputs


def should_run(task_type: str) -> bool:  # noqa: ARG001
    return is_trade_day()


def _latest_trade_date(df) -> str:
    if df.empty or "trade_date" not in df.columns:
        return datetime.now().strftime("%Y-%m-%d")
    return str(df["trade_date"].max())


def run_candidate(config_path: str | None = None) -> dict:
    cfg = load_config(config_path)
    setup_dirs(cfg)

    run_id = new_run_id("candidate")
    trigger_time = now_ts()

    daily_df = load_latest_stock_daily(cfg.trade_root)
    trade_date = _latest_trade_date(daily_df)

    # V1 minimal universe fallback: if index constituents unavailable, use all available codes.
    hs300_df = daily_df[["code"]].drop_duplicates() if not daily_df.empty else daily_df
    csi500_df = daily_df[["code"]].drop_duplicates() if not daily_df.empty else daily_df
    universe = build_universe(hs300_df, csi500_df)
    pool_df = daily_df[daily_df["code"].isin(universe)] if not daily_df.empty else daily_df

    features = build_features(pool_df)
    ranked = score_and_rank(features, int(cfg.raw.get("candidate_top_n", 10)), cfg.raw.get("factor_weights", {}))

    macro_snapshot = get_macro_snapshot(cfg)
    names = write_candidate_outputs(ranked, trade_date, macro_snapshot, cfg.output_root)

    fallback_items = [k for k, v in macro_snapshot.items() if isinstance(v, dict) and v.get("fallback")]
    msg = build_message("candidate", run_id, trigger_time, fallback_items)
    push_ok = publish(
        cfg.raw.get("feishu_webhook", ""),
        msg,
        int(cfg.raw.get("push_retry", 3)),
        int(cfg.raw.get("push_retry_backoff_seconds", 2)),
    )

    meta = {
        "run_id": run_id,
        "task_type": "candidate",
        "trigger_time": trigger_time,
        "data_trade_date": trade_date,
        "macro_snapshot_time": trigger_time,
        "fallback_items": fallback_items,
        "top10_count": int(len(ranked)),
        "push_status": "success" if push_ok else "failed",
        "error_message": "",
        "files": names,
    }
    append_jsonl(cfg.run_meta_file, meta)
    return meta


def run_review(config_path: str | None = None) -> dict:
    cfg = load_config(config_path)
    setup_dirs(cfg)

    run_id = new_run_id("review")
    trigger_time = now_ts()
    trade_date = datetime.now().strftime("%Y-%m-%d")
    macro_snapshot = get_macro_snapshot(cfg)
    fallback_items = [k for k, v in macro_snapshot.items() if isinstance(v, dict) and v.get("fallback")]

    review_payload = {
        "今日结论": "震荡",
        "证据链": "指数中性、成交一般、广度中性",
        "宏观与外盘影响": f"fallback_items={fallback_items}",
        "候选池跟踪": "待补充当日表现",
        "风险点": "免费源延迟",
        "明日观察点": "北向资金与A50",
    }
    names = write_review_outputs(review_payload, trade_date, cfg.output_root)

    msg = build_message("review", run_id, trigger_time, fallback_items)
    push_ok = publish(
        cfg.raw.get("feishu_webhook", ""),
        msg,
        int(cfg.raw.get("push_retry", 3)),
        int(cfg.raw.get("push_retry_backoff_seconds", 2)),
    )

    meta = {
        "run_id": run_id,
        "task_type": "review",
        "trigger_time": trigger_time,
        "data_trade_date": trade_date,
        "macro_snapshot_time": trigger_time,
        "fallback_items": fallback_items,
        "top10_count": 0,
        "push_status": "success" if push_ok else "failed",
        "error_message": "",
        "files": names,
    }
    append_jsonl(cfg.run_meta_file, meta)
    return meta


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python -m src.scheduler [candidate|review]")
        return 1

    task = sys.argv[1].strip().lower()
    if not should_run(task):
        print("非交易日，跳过")
        return 0

    if task == "candidate":
        result = run_candidate()
    elif task == "review":
        result = run_review()
    else:
        print("Unknown task type")
        return 1

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
