"""Core Stage abstraction for Codelesson pipelines."""

from typing import Any, Dict, Optional


class Stage:
    """Base unit of work in a Codelesson pipeline."""

    def __init__(self) -> None:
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

    def post(self, shared: Dict[str, Any], prep_res: Any, exec_res: Any) -> Optional[str]:
        """Persist outputs into shared store and return transition action."""
        return None

    def _exec(self, prep_res: Any) -> Any:
        return self.exec(prep_res)

    def run(self, shared: Dict[str, Any]) -> Optional[str]:
        """Execute prep -> exec -> post for this stage."""
        prep_res = self.prep(shared)
        exec_res = self._exec(prep_res)
        return self.post(shared, prep_res, exec_res)
