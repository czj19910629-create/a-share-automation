from src.publisher_feishu import build_message


def test_build_message_contains_run_id_and_fallback():
    text = build_message("candidate", "run_x", "2026-04-03 09:00:00", ["dxy"])
    assert "run_x" in text
    assert "fallback" in text.lower()
