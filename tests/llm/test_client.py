import logging

from codelesson.llm.cache import ResponseCache
from codelesson.llm.client import LLMClient


class FakeProvider:
    name = "FAKE"
    model = "fake-v1"

    def __init__(self) -> None:
        self.calls = 0

    def generate(self, prompt: str) -> str:
        self.calls += 1
        return f"reply:{self.calls}:{prompt}"


def test_llm_client_cache_and_bypass(tmp_path):
    prov = FakeProvider()
    cache = ResponseCache(str(tmp_path / "c.json"))
    logger = logging.getLogger("test.llm.client")
    client = LLMClient(provider=prov, cache=cache, logger=logger)

    assert client.call("p1", use_cache=True) == "reply:1:p1"
    assert client.call("p1", use_cache=True) == "reply:1:p1"
    assert prov.calls == 1
    assert client.call("p1", use_cache=False) == "reply:2:p1"
    assert prov.calls == 2
