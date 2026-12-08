from unittest.mock import patch

import pytest

from codelesson.pipeline.base import Stage


class FlakyStage(Stage):
    def __init__(self, fail_times: int, **kwargs) -> None:
        super().__init__(**kwargs)
        self.fail_times = fail_times
        self.calls = 0

    def exec(self, prep_res):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise RuntimeError("transient")
        return f"ok:{self.cur_retry}"


class FallbackStage(FlakyStage):
    def exec_fallback(self, prep_res, exc):
        return f"fallback:{exc}"


def test_stage_succeeds_after_retries():
    stage = FlakyStage(fail_times=2, max_retries=3, wait=0.5)
    with patch("codelesson.pipeline.base.time.sleep") as mock_sleep:
        result = stage._exec(None)
    assert result == "ok:2"
    assert mock_sleep.call_count == 2
    mock_sleep.assert_called_with(0.5)


def test_stage_raises_when_retries_exhausted():
    stage = FlakyStage(fail_times=5, max_retries=2, wait=0)
    with pytest.raises(RuntimeError, match="transient"):
        stage._exec(None)


def test_stage_uses_exec_fallback():
    stage = FallbackStage(fail_times=3, max_retries=2, wait=0)
    assert stage._exec(None) == "fallback:transient"
