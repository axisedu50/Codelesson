"""Local filesystem crawler for Codelesson."""

import os
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from codelesson.crawlers.filters import (
    is_dir_excluded,
    is_gitignored,
    load_gitignore_spec,
    normalize_path,
    normalize_patterns,
    should_include_file,
)
from codelesson.exceptions import CrawlError


def crawl_local_files(
    directory: str,
    include_patterns: Optional[Union[str, Set[str]]] = None,
    exclude_patterns: Optional[Union[str, Set[str]]] = None,
    max_file_size: Optional[int] = None,
    use_relative_paths: bool = True,
) -> Dict[str, Any]:
    """Crawl matching source files from a local directory."""
    if not os.path.isdir(directory):
        raise CrawlError(f"Directory does not exist: {directory}")

    inc = normalize_patterns(include_patterns)
    exc = normalize_patterns(exclude_patterns)
    gitignore_spec = load_gitignore_spec(directory)

    candidates: List[str] = []
    for root, dirs, filenames in os.walk(directory):
        kept_dirs = []
        for dirname in dirs:
            rel_dir = os.path.relpath(os.path.join(root, dirname), directory)
            if is_gitignored(rel_dir, gitignore_spec, is_dir=True):
                continue
            if is_dir_excluded(rel_dir, dirname, exc):
                continue
            kept_dirs.append(dirname)
        dirs[:] = kept_dirs

        for filename in sorted(filenames):
            candidates.append(os.path.join(root, filename))

    files_dict: Dict[str, str] = {}
    skipped_files: List[Tuple[str, str]] = []
    for filepath in candidates:
        relpath = normalize_path(os.path.relpath(filepath, directory))
        out_key = relpath if use_relative_paths else filepath

        if is_gitignored(relpath, gitignore_spec) or not should_include_file(
            relpath, inc, exc
        ):
            skipped_files.append((relpath, "excluded"))
            continue

        try:
            file_size = os.path.getsize(filepath)
        except OSError:
            skipped_files.append((relpath, "stat_error"))
            continue

        if max_file_size is not None and file_size > max_file_size:
            skipped_files.append((relpath, "size_limit"))
            continue

        try:
            with open(filepath, "r", encoding="utf-8-sig") as handle:
                files_dict[out_key] = handle.read()
        except (OSError, UnicodeDecodeError):
            skipped_files.append((relpath, "read_error"))

    return {
        "files": files_dict,
        "stats": {
            "downloaded_count": len(files_dict),
            "skipped_count": len(skipped_files),
            "skipped_files": skipped_files,
            "source": "local",
        },
    }
