from pathlib import Path

from src.common import append_jsonl, is_trade_day, new_run_id, read_json, write_json


def test_new_run_id_prefix():
    rid = new_run_id("candidate")
    assert rid.startswith("candidate_")


def test_is_trade_day_returns_bool():
    assert isinstance(is_trade_day(), bool)


def test_write_and_read_json_roundtrip(tmp_path: Path):
    target = tmp_path / "x" / "a.json"
    write_json(target, {"k": 1})
    assert read_json(target) == {"k": 1}


def test_append_jsonl_creates_file(tmp_path: Path):
    target = tmp_path / "logs" / "run.jsonl"
    append_jsonl(target, {"a": 1})
    text = target.read_text(encoding="utf-8")
    assert '"a": 1' in text
