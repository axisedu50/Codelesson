"""GitHub repository URL parsing helpers."""

from dataclasses import dataclass
from typing import Callable, Iterable, Optional
from urllib.parse import urlparse

from codelesson.exceptions import CrawlError


@dataclass(frozen=True)
class GitHubTarget:
    """Parsed components of a GitHub repository URL."""

    owner: str
    repo: str
    ref: Optional[str] = None
    subpath: str = ""
    is_ssh: bool = False


def is_ssh_repo_url(repo_url: str) -> bool:
    """Return True for git@ or .git clone URLs."""
    return repo_url.startswith("git@") or repo_url.endswith(".git")


def parse_github_url(
    repo_url: str,
    branch_names: Optional[Iterable[str]] = None,
    tree_checker: Optional[Callable[[str], bool]] = None,
) -> GitHubTarget:
    """Parse a GitHub HTTPS URL into owner, repo, ref, and subpath."""
    parsed = urlparse(repo_url)
    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) < 2:
        raise CrawlError(f"Invalid GitHub URL: {repo_url}")

    owner = parts[0]
    repo = parts[1].removesuffix(".git")
    ref: Optional[str] = None
    subpath = ""

    if len(parts) > 2 and parts[2] == "tree":
        if len(parts) < 4:
            raise CrawlError(f"Missing ref after /tree/ in URL: {repo_url}")
        remainder = "/".join(parts[3:])
        branches = sorted(list(branch_names or []), key=len, reverse=True)
        for name in branches:
            if remainder == name or remainder.startswith(f"{name}/"):
                ref = name
                subpath = remainder[len(name):].lstrip("/")
                break

        if ref is None:
            candidate_ref = parts[3]
            if tree_checker is None or tree_checker(candidate_ref):
                ref = candidate_ref
                subpath = "/".join(parts[4:])
            else:
                raise CrawlError(
                    f"Ref {candidate_ref!r} not found in {owner}/{repo}"
                )

    return GitHubTarget(
        owner=owner,
        repo=repo,
        ref=ref,
        subpath=subpath,
        is_ssh=is_ssh_repo_url(repo_url),
    )
