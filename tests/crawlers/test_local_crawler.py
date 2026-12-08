import pytest

from codelesson.crawlers.local import crawl_local_files
from codelesson.exceptions import CrawlError


def test_crawl_local_files_filters_and_binary(tmp_path):
    (tmp_path / ".gitignore").write_text("ignored.py\nsecret/\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print(1)", encoding="utf-8")
    (tmp_path / "src" / "ignored.py").write_text("x = 1", encoding="utf-8")
    (tmp_path / "src" / "huge.py").write_text("x" * 200, encoding="utf-8")
    (tmp_path / "src" / "bin.py").write_bytes(b"\xff\xfe\x00\x01")
    (tmp_path / "secret").mkdir()
    (tmp_path / "secret" / "key.py").write_text("k = 1", encoding="utf-8")

    events = []
    result = crawl_local_files(
        str(tmp_path),
        include_patterns={"*.py"},
        max_file_size=50,
        progress_callback=lambda cur, tot, p, st: events.append((p, st)),
    )
    assert list(result["files"].keys()) == ["src/app.py"]
    assert result["stats"]["downloaded_count"] == 1
    assert result["stats"]["skipped_count"] >= 3
    assert len(events) >= 4


def test_crawl_local_missing_dir(tmp_path):
    with pytest.raises(CrawlError, match="does not exist"):
        crawl_local_files(str(tmp_path / "missing"))
