import pytest

from codelesson.crawlers.github_url import is_ssh_repo_url, parse_github_url
from codelesson.exceptions import CrawlError


def test_parse_root_and_ssh_urls():
    target = parse_github_url("https://github.com/axisedu50/Codelesson")
    assert target.owner == "axisedu50"
    assert target.repo == "Codelesson"
    assert target.ref is None
    assert target.subpath == ""
    assert is_ssh_repo_url("git@github.com:axisedu50/Codelesson.git")
    assert is_ssh_repo_url("https://github.com/axisedu50/Codelesson.git")


def test_parse_slash_branch_and_commit_tree():
    target = parse_github_url(
        "https://github.com/org/proj/tree/feat/v2/src/pkg",
        branch_names=["main", "feat/v2"],
    )
    assert target.ref == "feat/v2"
    assert target.subpath == "src/pkg"

    commit_target = parse_github_url(
        "https://github.com/org/proj/tree/abc123def/lib",
        branch_names=["main"],
        tree_checker=lambda ref: ref == "abc123def",
    )
    assert commit_target.ref == "abc123def"
    assert commit_target.subpath == "lib"


def test_parse_invalid_urls():
    with pytest.raises(CrawlError):
        parse_github_url("https://github.com/onlyowner")
    with pytest.raises(CrawlError):
        parse_github_url(
            "https://github.com/org/proj/tree/missing/src",
            branch_names=["main"],
            tree_checker=lambda _: False,
        )
