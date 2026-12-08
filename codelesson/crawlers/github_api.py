"""GitHub REST API client and crawler."""

from typing import Any, Dict, List, Optional

import requests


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

    def fetch_branches(self, owner: str, repo: str) -> List[str]:
        """Return branch names for owner/repo."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/branches"
        resp = requests.get(url, headers=self.headers, timeout=self.timeout)
        if resp.status_code != 200:
            return []
        return [b["name"] for b in resp.json() if "name" in b]

    def check_tree(self, owner: str, repo: str, tree_sha: str) -> bool:
        """Return True if the tree/commit ref exists."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/git/trees/{tree_sha}"
        resp = requests.get(url, headers=self.headers, timeout=self.timeout)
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
        resp = requests.get(
            url, headers=self.headers, params=params, timeout=self.timeout
        )
        resp.raise_for_status()
        return resp.json()
