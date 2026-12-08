"""Default patterns and configuration settings for Codelesson."""

from dataclasses import dataclass, field
from typing import Optional, Set

DEFAULT_MAX_FILE_SIZE = 100_000
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_LANGUAGE = "english"
DEFAULT_MAX_ABSTRACTIONS = 10

DEFAULT_INCLUDE_PATTERNS: Set[str] = {
    "*.py",
    "*.js",
    "*.jsx",
    "*.ts",
    "*.tsx",
    "*.go",
    "*.java",
    "*.pyi",
    "*.pyx",
    "*.c",
    "*.cc",
    "*.cpp",
    "*.h",
    "*.md",
    "*.rst",
    "*Dockerfile",
    "*Makefile",
    "*.yaml",
    "*.yml",
}

DEFAULT_EXCLUDE_PATTERNS: Set[str] = {
    "assets/*",
    "data/*",
    "images/*",
    "public/*",
    "static/*",
    "temp/*",
    "*docs/*",
    "*venv/*",
    "*.venv/*",
    "*test*",
    "*tests/*",
    "*examples/*",
    "v1/*",
    "*dist/*",
    "*build/*",
    "*experimental/*",
    "*deprecated/*",
    "*misc/*",
    "*legacy/*",
    ".git/*",
    ".github/*",
    ".next/*",
    ".vscode/*",
    "*obj/*",
    "*bin/*",
    "*node_modules/*",
    "*.log",
}


@dataclass
class TutorialSettings:
    """Runtime configuration for generating a codebase tutorial."""

    repo_url: Optional[str] = None
    local_dir: Optional[str] = None
    project_name: Optional[str] = None
    github_token: Optional[str] = None
    output_dir: str = DEFAULT_OUTPUT_DIR
    include_patterns: Set[str] = field(
        default_factory=lambda: set(DEFAULT_INCLUDE_PATTERNS)
    )
    exclude_patterns: Set[str] = field(
        default_factory=lambda: set(DEFAULT_EXCLUDE_PATTERNS)
    )
    max_file_size: int = DEFAULT_MAX_FILE_SIZE
    language: str = DEFAULT_LANGUAGE
    use_cache: bool = True
    max_abstractions: int = DEFAULT_MAX_ABSTRACTIONS
    dry_run: bool = False
