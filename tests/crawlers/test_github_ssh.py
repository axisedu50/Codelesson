from pathlib import Path
from unittest.mock import patch

from codelesson.crawlers import crawl_github_files


def test_crawl_github_ssh_clone():
    def fake_clone(url, dest):
        root = Path(dest)
        (root / ".git").mkdir()
        (root / ".git" / "config").write_text("ignored", encoding="utf-8")
        (root / "main.py").write_text("print('hi')", encoding="utf-8")
        (root / "notes.txt").write_text("skip", encoding="utf-8")

    with patch("codelesson.crawlers.github_ssh.git.Repo.clone_from", side_effect=fake_clone):
        res = crawl_github_files(
            "git@github.com:axisedu50/demo.git",
            include_patterns={"*.py"},
        )
    assert res["files"] == {"main.py": "print('hi')"}
    assert res["stats"]["source"] == "ssh_clone"
