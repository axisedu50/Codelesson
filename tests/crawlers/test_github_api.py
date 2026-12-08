import base64
from unittest.mock import MagicMock, patch

import pytest

from codelesson.crawlers.github_api import crawl_github_api_files
from codelesson.exceptions import CrawlError


def _resp(status: int, json_data=None, text: str = "", headers=None):
    mock = MagicMock()
    mock.status_code = status
    mock.text = text
    mock.headers = headers or {}
    mock.json.return_value = json_data
    return mock


def test_crawl_github_api_files_walks_and_filters():
    encoded = base64.b64encode(b"print('b64')").decode("ascii")
    responses = {
        "https://api.github.com/repos/org/demo/branches": _resp(
            200, [{"name": "main"}]
        ),
        "https://api.github.com/repos/org/demo/contents/src": _resp(
            200,
            [
                {
                    "type": "file",
                    "name": "app.py",
                    "path": "src/app.py",
                    "size": 10,
                    "download_url": "https://raw.example/app.py",
                },
                {
                    "type": "file",
                    "name": "inline.py",
                    "path": "src/inline.py",
                    "size": 12,
                    "url": "https://api.example/inline.py",
                },
                {
                    "type": "dir",
                    "name": "tests",
                    "path": "src/tests",
                },
            ],
        ),
        "https://raw.example/app.py": _resp(
            200, text="x = 1", headers={"content-length": "5"}
        ),
        "https://api.example/inline.py": _resp(
            200, {"encoding": "base64", "content": encoded}
        ),
    }

    def fake_get(url, headers=None, params=None, timeout=None):
        return responses[url]

    with patch("codelesson.crawlers.github_api.requests.get", side_effect=fake_get):
        out = crawl_github_api_files(
            "https://github.com/org/demo/tree/main/src",
            use_relative_paths=True,
            include_patterns={"*.py"},
            exclude_patterns={"*tests*"},
        )
    assert out["files"] == {"app.py": "x = 1", "inline.py": "print('b64')"}


def test_crawl_github_api_404_raises():
    with patch("codelesson.crawlers.github_api.requests.get", return_value=_resp(404)):
        with pytest.raises(CrawlError, match="404"):
            crawl_github_api_files("https://github.com/org/missing")
