from codelesson.llm.cache import ResponseCache


def test_cache_roundtrip_and_model_scoping(tmp_path):
    cache = ResponseCache(str(tmp_path / "cache.json"))
    assert cache.get("GEMINI", "m1", "hi") is None
    cache.set("GEMINI", "m1", "hi", "hello")
    assert cache.get("GEMINI", "m1", "hi") == "hello"
    assert cache.get("GEMINI", "m2", "hi") is None


def test_cache_handles_corrupt_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not valid json", encoding="utf-8")
    cache = ResponseCache(str(path))
    assert cache.load() == {}
    cache.set("OLLAMA", "llama", "p", "ok")
    assert cache.get("OLLAMA", "llama", "p") == "ok"
