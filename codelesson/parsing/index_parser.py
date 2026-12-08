"""Helpers for parsing and validating indexed LLM output entries."""

from typing import Any

from codelesson.exceptions import ResponseParseError


def parse_indexed_entry(entry: Any, context: str = "entry") -> int:
    """Parse an integer index from `int` or `idx # comment` strings."""
    try:
        if isinstance(entry, int) and not isinstance(entry, bool):
            return entry
        raw = str(entry).split("#", 1)[0].strip()
        return int(raw)
    except (ValueError, TypeError) as exc:
        raise ResponseParseError(
            f"Could not parse index from {context}: {entry!r}"
        ) from exc


def validate_index_bounds(idx: int, total: int, label: str = "item") -> int:
    """Ensure 0 <= idx < total or raise ResponseParseError."""
    if not (0 <= idx < total):
        raise ResponseParseError(
            f"Invalid index {idx} for {label}. Expected 0..{total - 1}."
        )
    return idx
