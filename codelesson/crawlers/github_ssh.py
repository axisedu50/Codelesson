"""SSH / .git clone crawler using GitPython."""

import os
import tempfile
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import git

from codelesson.crawlers.filters import (
    is_dir_excluded,
    normalize_path,
    normalize_patterns,
    should_include_file,
)
from codelesson.exceptions import CrawlError


def crawl_github_ssh_files(
    repo_url: str,
    max_file_size: int = 1 * 1024 * 1024,
    include_patterns: Optional[Union[str, Set[str]]] = None,
    exclude_patterns: Optional[Union[str, Set[str]]] = None,
) -> Dict[str, Any]:
    """Clone a git/SSH repository into a temporary folder and collect files."""
    inc = normalize_patterns(include_patterns)
    exc = normalize_patterns(exclude_patterns)
    files: Dict[str, str] = {}
    skipped_files: List[Tuple[str, int]] = []

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        try:
            git.Repo.clone_from(repo_url, tmpdir)
        except Exception as exc_err:
            raise CrawlError(f"Error cloning repo {repo_url}: {exc_err}") from exc_err

        for root, dirs, filenames in os.walk(tmpdir):
            dirs[:] = [
                d
                for d in dirs
                if d != ".git"
                and not is_dir_excluded(
                    os.path.relpath(os.path.join(root, d), tmpdir), d, exc
                )
            ]
            for filename in sorted(filenames):
                abs_path = os.path.join(root, filename)
                rel_path = normalize_path(os.path.relpath(abs_path, tmpdir))
                if not should_include_file(rel_path, inc, exc):
                    continue
                try:
                    file_size = os.path.getsize(abs_path)
                except OSError:
                    continue
                if file_size > max_file_size:
                    skipped_files.append((rel_path, file_size))
                    continue
                try:
                    with open(abs_path, "r", encoding="utf-8-sig") as handle:
                        files[rel_path] = handle.read()
                except (OSError, UnicodeDecodeError):
                    continue

    return {
        "files": files,
        "stats": {
            "downloaded_count": len(files),
            "skipped_count": len(skipped_files),
            "skipped_files": skipped_files,
            "base_path": None,
            "include_patterns": inc,
            "exclude_patterns": exc,
            "source": "ssh_clone",
        },
    }
