"""Unified LLM client combining logging, response caching, and providers."""

import logging
from typing import Optional

from codelesson.llm.cache import ResponseCache
from codelesson.llm.providers import LLMProvider, build_provider
from codelesson.logging_utils import get_llm_logger


class LLMClient:
    """Facade over LLMProvider with disk caching and call logging."""

    def __init__(
        self,
        provider: Optional[LLMProvider] = None,
        cache: Optional[ResponseCache] = None,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self._provider = provider
        self.cache = cache or ResponseCache()
        self.logger = logger or get_llm_logger()

    @property
    def provider(self) -> LLMProvider:
        if self._provider is None:
            self._provider = build_provider()
        return self._provider

    def call(self, prompt: str, use_cache: bool = True) -> str:
        """Execute prompt with optional response caching and logging."""
        self.logger.info("PROMPT: %s", prompt)
        prov = self.provider
        if use_cache:
            cached = self.cache.get(prov.name, prov.model, prompt)
            if cached is not None:
                self.logger.info("RESPONSE (cached): %s", cached)
                return cached

        response = prov.generate(prompt)
        self.logger.info("RESPONSE: %s", response)
        if use_cache:
            self.cache.set(prov.name, prov.model, prompt, response)
        return response


def call_llm(prompt: str, use_cache: bool = True) -> str:
    """Convenience wrapper executing a single prompt through LLMClient."""
    return LLMClient().call(prompt, use_cache=use_cache)
