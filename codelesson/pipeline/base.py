"""Core Stage abstraction for Codelesson pipelines."""

import time
from typing import Any, Callable, Dict, Optional


class Stage:
    """Base unit of work in a Codelesson pipeline with retry support."""

    def __init__(self, max_retries: int = 1, wait: float = 0.0) -> None:
        self.max_retries = max(1, max_retries)
        self.wait = max(0.0, wait)
        self.params: Dict[str, Any] = {}
        self.successors: Dict[str, Stage] = {}
        self.cur_retry: int = 0

    def set_params(self, params: Dict[str, Any]) -> None:
        """Attach runtime parameters to this stage."""
        self.params = params

    def next(self, stage: "Stage", action: str = "default") -> "Stage":
        """Register a successor stage for the given transition action."""
        self.successors[action] = stage
        return stage

    def __rshift__(self, other: "Stage") -> "Stage":
        """Chain stages linearly using `stage_a >> stage_b`."""
        return self.next(other)

    def prep(self, shared: Dict[str, Any]) -> Any:
        """Prepare inputs from the shared pipeline store."""
        return None

    def exec(self, prep_res: Any) -> Any:
        """Execute core computation using prepared inputs."""
        return None

    def exec_fallback(self, prep_res: Any, exc: Exception) -> Any:
        """Handle final failure after retries are exhausted."""
        raise exc

    def post(self, shared: Dict[str, Any], prep_res: Any, exec_res: Any) -> Optional[str]:
        """Persist outputs into shared store and return transition action."""
        return None

    def _exec(
        self,
        prep_res: Any,
        on_retry: Optional[Callable[[int, Exception], None]] = None,
    ) -> Any:
        for attempt in range(self.max_retries):
            self.cur_retry = attempt
            try:
                return self.exec(prep_res)
            except Exception as exc:
                if attempt == self.max_retries - 1:
                    return self.exec_fallback(prep_res, exc)
                if on_retry is not None:
                    on_retry(attempt + 1, exc)
                if self.wait > 0:
                    time.sleep(self.wait)
        return None

    def run(self, shared: Dict[str, Any]) -> Optional[str]:
        """Execute prep -> exec -> post for this stage."""
        prep_res = self.prep(shared)
        exec_res = self._exec(prep_res)
        return self.post(shared, prep_res, exec_res)
