"""GitHub REST API client and crawler."""

import base64
import time
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import requests

from codelesson.crawlers.filters import (
    is_dir_excluded,
    normalize_patterns,
    should_include_file,
)
from codelesson.crawlers.github_url import parse_github_url
from codelesson.exceptions import CrawlError


class GitHubClient:
    """Lightweight wrapper around GitHub REST v3 repository endpoints."""

    BASE_URL = "https://api.github.com"

    def __init__(
        self,
        token: Optional[str] = None,
        timeout: tuple[int, int] = (30, 30),
    ) -> None:
        self.token = token
        self.timeout = timeout
        self.headers: Dict[str, str] = {"Accept": "application/vnd.github.v3+json"}
        if token:
            self.headers["Authorization"] = f"token {token}"

    def _get(
        self, url: str, params: Optional[Dict[str, str]] = None
    ) -> requests.Response:
        resp = requests.get(
            url, headers=self.headers, params=params or {}, timeout=self.timeout
        )
        if resp.status_code == 403 and "rate limit" in resp.text.lower():
            reset_ts = int(resp.headers.get("X-RateLimit-Reset", 0))
            wait_seconds = max(reset_ts - time.time(), 0) + 1
            time.sleep(wait_seconds)
            return self._get(url, params=params)
        return resp

    def fetch_branches(self, owner: str, repo: str) -> List[str]:
        """Return branch names for owner/repo."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/branches"
        resp = self._get(url)
        if resp.status_code == 404:
            hint = (
                "Provide a valid GITHUB_TOKEN for private repositories."
                if not self.token
                else "Verify the repository exists and token has access."
            )
            raise CrawlError(f"Repository {owner}/{repo} not found (404). {hint}")
        if resp.status_code != 200:
            raise CrawlError(
                f"Failed to fetch branches for {owner}/{repo}: {resp.status_code}"
            )
        return [b["name"] for b in resp.json() if "name" in b]

    def check_tree(self, owner: str, repo: str, tree_sha: str) -> bool:
        """Return True if the tree/commit ref exists."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/git/trees/{tree_sha}"
        return self._get(url).status_code == 200

    def fetch_contents(
        self,
        owner: str,
        repo: str,
        path: str = "",
        ref: Optional[str] = None,
    ) -> Any:
        """Fetch repository contents JSON for a file or directory."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/contents/{path}"
        params = {"ref": ref} if ref is not None else {}
        resp = self._get(url, params=params)
        if resp.status_code == 404:
            raise CrawlError(f"Path {path!r} not found in {owner}/{repo} (404).")
        if resp.status_code != 200:
            raise CrawlError(
                f"Error fetching {path!r}: {resp.status_code} {resp.text}"
            )
        return resp.json()

    def download_raw(self, url: str) -> requests.Response:
        """Download raw file bytes/text from a download_url."""
        return self._get(url)


def crawl_github_api_files(
    repo_url: str,
    token: Optional[str] = None,
    max_file_size: int = 1 * 1024 * 1024,
    use_relative_paths: bool = False,
    include_patterns: Optional[Union[str, Set[str]]] = None,
    exclude_patterns: Optional[Union[str, Set[str]]] = None,
) -> Dict[str, Any]:
    """Crawl matching files from an HTTPS GitHub URL via REST API."""
    client = GitHubClient(token=token)
    inc = normalize_patterns(include_patterns)
    exc = normalize_patterns(exclude_patterns)

    # Pre-fetch branches only when URL specifies /tree/
    branches: Optional[List[str]] = None
    if "/tree/" in repo_url:
        prelim = parse_github_url(repo_url.split("/tree/")[0])
        branches = client.fetch_branches(prelim.owner, prelim.repo)
        target = parse_github_url(
            repo_url,
            branch_names=branches,
            tree_checker=lambda ref: client.check_tree(prelim.owner, prelim.repo, ref),
        )
    else:
        target = parse_github_url(repo_url)

    files: Dict[str, str] = {}
    skipped_files: List[Tuple[str, int]] = []

    def _relative(item_path: str) -> str:
        if use_relative_paths and target.subpath:
            if item_path.startswith(target.subpath):
                return item_path[len(target.subpath):].lstrip("/")
        return item_path

    def _walk(path: str) -> None:
        contents = client.fetch_contents(
            target.owner, target.repo, path=path, ref=target.ref
        )
        items = contents if isinstance(contents, list) else [contents]
        for item in items:
            item_path = item["path"]
            rel_path = _relative(item_path)
            if item["type"] == "file":
                if not should_include_file(rel_path, inc, exc):
                    continue
                size = int(item.get("size", 0))
                if size > max_file_size:
                    skipped_files.append((item_path, size))
                    continue
                dl_url = item.get("download_url")
                if dl_url:
                    file_resp = client.download_raw(dl_url)
                    clen = int(file_resp.headers.get("content-length", 0) or 0)
                    if clen > max_file_size:
                        skipped_files.append((item_path, clen))
                        continue
                    if file_resp.status_code == 200:
                        files[rel_path] = file_resp.text
                else:
                    data = client._get(item["url"]).json()
                    if data.get("encoding") == "base64" and "content" in data:
                        est = int(len(data["content"]) * 0.75)
                        if est > max_file_size:
                            skipped_files.append((item_path, est))
                            continue
                        files[rel_path] = base64.b64decode(
                            data["content"]
                        ).decode("utf-8")
            elif item["type"] == "dir":
                dir_name = item["name"]
                if is_dir_excluded(rel_path, dir_name, exc) or is_dir_excluded(
                    item_path, dir_name, exc
                ):
                    continue
                _walk(item_path)

    _walk(target.subpath)
    return {
        "files": files,
        "stats": {
            "downloaded_count": len(files),
            "skipped_count": len(skipped_files),
            "skipped_files": skipped_files,
            "base_path": target.subpath if use_relative_paths else None,
            "include_patterns": inc,
            "exclude_patterns": exc,
            "source": "github_api",
        },
    }
