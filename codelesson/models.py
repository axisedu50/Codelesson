"""Typed data models shared across Codelesson pipeline stages."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class SourceFile:
    """Represents a single source file collected by a crawler."""

    path: str
    content: str


@dataclass
class Abstraction:
    """Core architectural concept identified in the codebase."""

    name: str
    description: str
    files: List[int] = field(default_factory=list)


@dataclass(frozen=True)
class Relationship:
    """Directed interaction edge between two abstraction indices."""

    source: int
    target: int
    label: str


@dataclass
class RelationshipGraph:
    """Project summary and directed abstraction interactions."""

    summary: str
    details: List[Relationship] = field(default_factory=list)


@dataclass(frozen=True)
class ChapterMetadata:
    """Filename and display title metadata for a tutorial chapter."""

    number: int
    title: str
    filename: str


@dataclass
class ChapterOutput:
    """Rendered chapter file name and Markdown body."""

    filename: str
    content: str


@dataclass
class CrawlStats:
    """Summary statistics from a repository or directory crawl."""

    downloaded_count: int = 0
    skipped_count: int = 0
    source: str = "local"
    base_path: Optional[str] = None
    extras: Dict[str, object] = field(default_factory=dict)
