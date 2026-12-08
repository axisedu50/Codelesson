from codelesson.logging_utils import get_app_logger, get_llm_logger


def test_get_llm_logger_writes_utf8_file(tmp_path, monkeypatch):
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    logger = get_llm_logger()
    logger.info("Prompt test with unicode: café 🚀")
    for handler in list(logger.handlers):
        handler.flush()
        handler.close()
        logger.removeHandler(handler)

    log_files = list(tmp_path.glob("llm_calls_*.log"))
    assert len(log_files) == 1
    content = log_files[0].read_text(encoding="utf-8")
    assert "café 🚀" in content


def test_get_app_logger_level():
    quiet_logger = get_app_logger(verbose=False)
    assert quiet_logger.level == 20
    verbose_logger = get_app_logger(verbose=True)
    assert verbose_logger.level == 10
