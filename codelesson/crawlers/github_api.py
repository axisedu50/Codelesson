"""GitHub REST API client and crawler."""

import time
from typing import Any, Dict, List, Optional

import requests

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

    def _get(self, url: str, params: Optional[Dict[str, str]] = None) -> requests.Response:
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
        resp = self._get(url)
        return resp.status_code == 200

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
