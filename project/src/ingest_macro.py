from typing import Any

from src.common import AppConfig, append_jsonl, now_ts, read_json, write_json


def apply_fallback(primary: dict[str, Any], cached: dict[str, Any]) -> dict[str, dict[str, Any]]:
    snapshot: dict[str, dict[str, Any]] = {}
    symbols = set(primary.keys()) | set(cached.keys())
    for symbol in symbols:
        value = primary.get(symbol)
        if value is None:
            snapshot[symbol] = {
                "value": cached.get(symbol),
                "fallback": True,
                "source": "cache",
            }
        else:
            snapshot[symbol] = {
                "value": value,
                "fallback": False,
                "source": "primary",
            }
    return snapshot


def get_macro_snapshot(cfg: AppConfig) -> dict[str, dict[str, Any]]:
    symbols = cfg.raw.get("macro_symbols", [])
    primary = {s: None for s in symbols}

    cache_obj = read_json(cfg.macro_cache_file) or {}
    cached_values: dict[str, Any] = cache_obj.get("values", {}) if isinstance(cache_obj, dict) else {}

    snapshot = apply_fallback(primary, cached_values)

    write_json(
        cfg.macro_cache_file,
        {
            "snapshot_time": now_ts(),
            "values": {k: v.get("value") for k, v in snapshot.items()},
        },
    )
    append_jsonl(cfg.macro_history_file, {"snapshot_time": now_ts(), "snapshot": snapshot})
    return snapshot
