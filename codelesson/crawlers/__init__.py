"""Unified repository and directory crawlers for Codelesson."""

from typing import Any, Dict, Optional, Set, Union

from codelesson.crawlers.github_api import crawl_github_api_files
from codelesson.crawlers.github_ssh import crawl_github_ssh_files
from codelesson.crawlers.github_url import is_ssh_repo_url
from codelesson.crawlers.local import crawl_local_files


def crawl_github_files(
    repo_url: str,
    token: Optional[str] = None,
    max_file_size: int = 1 * 1024 * 1024,
    use_relative_paths: bool = False,
    include_patterns: Optional[Union[str, Set[str]]] = None,
    exclude_patterns: Optional[Union[str, Set[str]]] = None,
) -> Dict[str, Any]:
    """Crawl a GitHub repository via SSH clone or GitHub REST API."""
    if is_ssh_repo_url(repo_url):
        return crawl_github_ssh_files(
            repo_url=repo_url,
            max_file_size=max_file_size,
            include_patterns=include_patterns,
            exclude_patterns=exclude_patterns,
        )
    return crawl_github_api_files(
        repo_url=repo_url,
        token=token,
        max_file_size=max_file_size,
        use_relative_paths=use_relative_paths,
        include_patterns=include_patterns,
        exclude_patterns=exclude_patterns,
    )


__all__ = ["crawl_github_files", "crawl_local_files"]
