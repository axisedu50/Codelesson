"""Resilient YAML extraction from LLM Markdown responses."""

import re
from typing import Any

import yaml

from codelesson.exceptions import ResponseParseError

_FENCE_RE = re.compile(r"```(?:ya?ml)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_yaml_block(text: str) -> str:
    """Extract YAML content from a fenced block or return stripped text."""
    match = _FENCE_RE.search(text or "")
    if match:
        return match.group(1).strip()
    return (text or "").strip()


def parse_yaml_response(text: str) -> Any:
    """Extract and parse YAML from an LLM response string."""
    yaml_str = extract_yaml_block(text)
    if not yaml_str:
        raise ResponseParseError("LLM response contained no YAML content.")
    try:
        return yaml.safe_load(yaml_str)
    except yaml.YAMLError as exc:
        raise ResponseParseError(f"Invalid YAML in LLM response: {exc}") from exc
