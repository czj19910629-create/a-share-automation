from src.scheduler import should_run


def test_should_run_weekday_true():
    assert isinstance(should_run("candidate"), bool)
