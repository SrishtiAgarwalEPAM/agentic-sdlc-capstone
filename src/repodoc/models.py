"""Normalized data structures for repodoc snapshot collection."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


NOT_FOUND = "Not Found"


@dataclass
class HealthInventory:
    """Five health-check states used by the report."""

    readme: str = "missing"
    license: str = "missing"
    ci: str = "missing"
    tests: str = "missing"
    dependency_manifest: str = "missing"

    @property
    def manifest(self) -> str:
        """Compatibility alias for dependency-manifest state."""
        return self.dependency_manifest


@dataclass
class Snapshot:
    """A normalized repository snapshot before Markdown rendering."""

    metadata: dict[str, Any] = field(default_factory=dict)
    health: HealthInventory = field(default_factory=HealthInventory)
    readme: str = ""
    release: dict[str, Any] | None = None
    commits: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sensitive_file_count: int = 0
    empty: bool = False
