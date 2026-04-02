from __future__ import annotations

from typing import Iterable

import requests

from src.common import retry_with_backoff


def build_message(task_type: str, run_id: str, data_ts: str, fallback_items: Iterable[str]) -> str:
    fallback_str = ", ".join(fallback_items) if list(fallback_items) else "none"
    return (
        f"task={task_type}\n"
        f"run_id={run_id}\n"
        f"data_ts={data_ts}\n"
        f"fallback={fallback_str}"
    )


def publish(webhook: str, text: str, retries: int, backoff_seconds: int) -> bool:
    if not webhook:
        return False

    def _send() -> bool:
        resp = requests.post(webhook, json={"msg_type": "text", "content": {"text": text}}, timeout=10)
        if resp.status_code >= 300:
            raise RuntimeError(f"feishu push failed: {resp.status_code}")
        return True

    return bool(retry_with_backoff(_send, retries, backoff_seconds))
