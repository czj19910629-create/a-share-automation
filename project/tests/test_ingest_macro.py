from src.ingest_macro import apply_fallback


def test_apply_fallback_marks_flag_when_primary_missing():
    primary = {"dxy": None}
    cached = {"dxy": 103.2}
    snap = apply_fallback(primary, cached)
    assert snap["dxy"]["value"] == 103.2
    assert snap["dxy"]["fallback"] is True


def test_apply_fallback_uses_primary_when_present():
    primary = {"dxy": 104.0}
    cached = {"dxy": 103.2}
    snap = apply_fallback(primary, cached)
    assert snap["dxy"]["value"] == 104.0
    assert snap["dxy"]["fallback"] is False
