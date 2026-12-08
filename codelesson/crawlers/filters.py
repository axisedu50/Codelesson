"""Path normalization, .gitignore, and glob filtering utilities."""

import fnmatch
import os
from pathlib import PurePosixPath
from typing import Optional, Set, Union

import pathspec


def normalize_path(path: str) -> str:
    """Normalize path separators to POSIX forward slashes."""
    return path.replace("\\", "/")


def normalize_patterns(
    patterns: Optional[Union[str, Set[str]]],
) -> Optional[Set[str]]:
    """Coerce a single glob pattern or set into a normalized set."""
    if not patterns:
        return None
    if isinstance(patterns, str):
        return {patterns}
    return set(patterns)


def load_gitignore_spec(directory: str) -> Optional[pathspec.PathSpec]:
    """Load .gitignore rules from directory if present."""
    gitignore_path = os.path.join(directory, ".gitignore")
    if not os.path.exists(gitignore_path):
        return None
    try:
        with open(gitignore_path, "r", encoding="utf-8-sig") as handle:
            lines = handle.readlines()
        return pathspec.PathSpec.from_lines("gitwildmatch", lines)
    except OSError:
        return None


def is_gitignored(
    rel_path: str,
    gitignore_spec: Optional[pathspec.PathSpec],
    is_dir: bool = False,
) -> bool:
    """Return True if rel_path matches the loaded .gitignore spec."""
    if gitignore_spec is None:
        return False
    posix_path = normalize_path(rel_path).rstrip("/")
    if is_dir:
        return gitignore_spec.match_file(f"{posix_path}/")
    return gitignore_spec.match_file(posix_path)


def should_include_file(
    rel_path: str,
    include_patterns: Optional[Set[str]] = None,
    exclude_patterns: Optional[Set[str]] = None,
) -> bool:
    """Return True if rel_path matches include_patterns and not exclude_patterns."""
    posix_path = normalize_path(rel_path)
    file_name = PurePosixPath(posix_path).name

    if include_patterns:
        included = any(
            fnmatch.fnmatch(posix_path, pat) or fnmatch.fnmatch(file_name, pat)
            for pat in include_patterns
        )
    else:
        included = True

    if not included:
        return False

    if exclude_patterns:
        excluded = any(
            fnmatch.fnmatch(posix_path, pat) for pat in exclude_patterns
        )
        if excluded:
            return False

    return True


def is_dir_excluded(
    rel_dir: str,
    dir_name: str,
    exclude_patterns: Optional[Set[str]] = None,
) -> bool:
    """Return True if a directory matches any exclude pattern."""
    if not exclude_patterns:
        return False
    posix_dir = normalize_path(rel_dir).rstrip("/")
    probe = f"{posix_dir}/__probe__"
    return any(
        fnmatch.fnmatch(posix_dir, pat)
        or fnmatch.fnmatch(dir_name, pat)
        or fnmatch.fnmatch(probe, pat)
        for pat in exclude_patterns
    )
