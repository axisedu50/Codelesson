"""Pipeline runner orchestrating connected Stage instances."""

from typing import Any, Dict, Optional

from codelesson.pipeline.base import Stage


class Pipeline:
    """Executes a directed graph of Stage instances over a shared context."""

    def __init__(self, start: Stage) -> None:
        self.start = start

    def run(self, shared: Dict[str, Any]) -> Optional[str]:
        """Run stages sequentially following returned transition actions."""
        current: Optional[Stage] = self.start
        last_action: Optional[str] = None
        while current is not None:
            prep_res = current.prep(shared)
            exec_res = current._exec(prep_res)
            action = current.post(shared, prep_res, exec_res)
            last_action = action
            next_key = action or "default"
            current = current.successors.get(next_key)
        return last_action
