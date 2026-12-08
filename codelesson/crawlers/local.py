"""Local filesystem crawler for Codelesson."""

import os
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union

from codelesson.crawlers.filters import (
    is_dir_excluded,
    is_gitignored,
    load_gitignore_spec,
    normalize_path,
    normalize_patterns,
    should_include_file,
)
from codelesson.exceptions import CrawlError

ProgressCallback = Callable[[int, int, str, str], None]


def crawl_local_files(
    directory: str,
    include_patterns: Optional[Union[str, Set[str]]] = None,
    exclude_patterns: Optional[Union[str, Set[str]]] = None,
    max_file_size: Optional[int] = None,
    use_relative_paths: bool = True,
    progress_callback: Optional[ProgressCallback] = None,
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
    total = len(candidates)
    for idx, filepath in enumerate(candidates, start=1):
        relpath = normalize_path(os.path.relpath(filepath, directory))
        out_key = relpath if use_relative_paths else filepath
        status = "processed"

        if is_gitignored(relpath, gitignore_spec) or not should_include_file(
            relpath, inc, exc
        ):
            status = "skipped (excluded)"
            skipped_files.append((relpath, "excluded"))
        else:
            try:
                file_size = os.path.getsize(filepath)
            except OSError:
                status = "skipped (stat error)"
                skipped_files.append((relpath, "stat_error"))
            else:
                if max_file_size is not None and file_size > max_file_size:
                    status = "skipped (size limit)"
                    skipped_files.append((relpath, "size_limit"))
                else:
                    try:
                        with open(filepath, "r", encoding="utf-8-sig") as handle:
                            files_dict[out_key] = handle.read()
                    except (OSError, UnicodeDecodeError):
                        status = "skipped (read error)"
                        skipped_files.append((relpath, "read_error"))

        if progress_callback is not None:
            progress_callback(idx, total, relpath, status)

    return {
        "files": files_dict,
        "stats": {
            "downloaded_count": len(files_dict),
            "skipped_count": len(skipped_files),
            "skipped_files": skipped_files,
            "source": "local",
        },
    }
