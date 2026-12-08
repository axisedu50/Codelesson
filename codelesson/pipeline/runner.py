"""Pipeline runner orchestrating connected Stage instances."""

from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional

from codelesson.pipeline.base import Stage


@dataclass
class PipelineHooks:
    """Optional lifecycle callbacks invoked during pipeline execution."""

    on_stage_start: Optional[Callable[[Stage], None]] = None
    on_stage_end: Optional[Callable[[Stage, Optional[str]], None]] = None
    on_stage_retry: Optional[Callable[[Stage, int, Exception], None]] = None


class Pipeline:
    """Executes a directed graph of Stage instances over a shared context."""

    def __init__(
        self,
        start: Stage,
        hooks: Optional[PipelineHooks] = None,
    ) -> None:
        self.start = start
        self.hooks = hooks or PipelineHooks()

    def run(self, shared: Dict[str, Any]) -> Optional[str]:
        """Run stages sequentially following returned transition actions."""
        current: Optional[Stage] = self.start
        last_action: Optional[str] = None
        while current is not None:
            if self.hooks.on_stage_start is not None:
                self.hooks.on_stage_start(current)
            prep_res = current.prep(shared)
            retry_cb = (
                (lambda attempt, exc, st=current: self.hooks.on_stage_retry(st, attempt, exc))
                if self.hooks.on_stage_retry is not None
                else None
            )
            exec_res = current._exec(prep_res, on_retry=retry_cb)
            action = current.post(shared, prep_res, exec_res)
            if self.hooks.on_stage_end is not None:
                self.hooks.on_stage_end(current, action)
            last_action = action
            next_key = action or "default"
            current = current.successors.get(next_key)
        return last_action
