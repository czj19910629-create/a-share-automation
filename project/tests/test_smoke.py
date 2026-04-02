from pathlib import Path


def test_project_structure_exists():
    base = Path("project")
    assert (base / "config/settings.yaml").exists()
    assert (base / "src/common.py").exists()
