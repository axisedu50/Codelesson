"""Batch processing stage for Codelesson pipelines."""

from typing import Any, Callable, Iterable, List, Optional

from codelesson.pipeline.base import Stage


class BatchStage(Stage):
    """Executes `exec(item)` sequentially over each item returned by `prep()`."""

    def _exec(
        self,
        items: Optional[Iterable[Any]],
        on_retry: Optional[Callable[[int, Exception], None]] = None,
    ) -> List[Any]:
        results: List[Any] = []
        for item in items or []:
            results.append(super()._exec(item, on_retry=on_retry))
        return results
