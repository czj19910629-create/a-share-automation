import json
import time
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import yaml


BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass
class AppConfig:
    raw: dict[str, Any]

    @property
    def trade_root(self) -> Path:
        return Path(self.raw["trade_root"])

    @property
    def output_root(self) -> Path:
        return BASE_DIR / self.raw["output_root"]

    @property
    def log_file(self) -> Path:
        return BASE_DIR / self.raw["log_file"]

    @property
    def run_meta_file(self) -> Path:
        return BASE_DIR / self.raw["run_meta_file"]

    @property
    def macro_cache_file(self) -> Path:
        return BASE_DIR / self.raw["macro_cache_file"]

    @property
    def macro_history_file(self) -> Path:
        return BASE_DIR / self.raw["macro_history_file"]


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_config(config_path: str | None = None) -> AppConfig:
    cfg = Path(config_path) if config_path else BASE_DIR / "config/settings.yaml"
    with cfg.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return AppConfig(raw=raw)


def now_ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def new_run_id(task_type: str) -> str:
    return f"{task_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    ensure_parent(path)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_json(path: Path, obj: dict[str, Any]) -> None:
    ensure_parent(path)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def retry_with_backoff(func: Callable[[], Any], retries: int, base_wait: int) -> Any:
    last_exc: Exception | None = None
    for i in range(retries):
        try:
            return func()
        except Exception as e:  # noqa: BLE001
            last_exc = e
            if i < retries - 1:
                time.sleep(base_wait * (2 ** i))
    if last_exc is not None:
        raise last_exc
    return None


def is_trade_day() -> bool:
    return datetime.now().weekday() < 5


def setup_dirs(cfg: AppConfig) -> None:
    cfg.output_root.mkdir(parents=True, exist_ok=True)
    (cfg.output_root / "candidates").mkdir(parents=True, exist_ok=True)
    (cfg.output_root / "reviews").mkdir(parents=True, exist_ok=True)
    ensure_parent(cfg.log_file)
    ensure_parent(cfg.run_meta_file)
    ensure_parent(cfg.macro_cache_file)
    ensure_parent(cfg.macro_history_file)
