"""Disk-backed JSON cache for LLM responses."""

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, Optional


class ResponseCache:
    """Persistent JSON response cache keyed by provider, model, and prompt."""

    def __init__(self, cache_path: str = "llm_cache.json") -> None:
        self.cache_path = Path(cache_path)

    @staticmethod
    def make_key(provider: str, model: str, prompt: str) -> str:
        """Build a deterministic SHA-256 cache key."""
        payload = f"{provider}:{model}:{prompt}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def load(self) -> Dict[str, str]:
        """Load cached responses from disk, returning empty dict on error."""
        if not self.cache_path.exists():
            return {}
        try:
            data = json.loads(self.cache_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def save(self, cache: Dict[str, str]) -> None:
        """Atomically persist cache dictionary to disk."""
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.cache_path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(cache, indent=2), encoding="utf-8")
        os.replace(tmp_path, self.cache_path)

    def get(self, provider: str, model: str, prompt: str) -> Optional[str]:
        """Retrieve a cached response if present."""
        key = self.make_key(provider, model, prompt)
        return self.load().get(key)

    def set(self, provider: str, model: str, prompt: str, response: str) -> None:
        """Store a response in the cache and persist atomically."""
        cache = self.load()
        cache[self.make_key(provider, model, prompt)] = response
        self.save(cache)
