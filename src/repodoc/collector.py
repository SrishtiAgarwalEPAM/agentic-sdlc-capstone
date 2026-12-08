"""Snapshot collection and health inventory for repodoc."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from .errors import OptionalDataError
from .models import NOT_FOUND, HealthInventory, Snapshot
from .privacy import count_sensitive_files, readme_excerpt


_README_NAMES = re.compile(
    r"^(?:readme(?:\.md|\.markdown|\.txt)?)$", re.IGNORECASE
)
_LICENSE_NAMES = re.compile(
    r"^(?:license|licence|copying|copyright)(?:\..*)?$",
    re.IGNORECASE,
)
_TEST_FILE = re.compile(
    r"(?:^|[/\\])(?:test|tests|__tests__|spec|specs)(?:[/\\]|$)"
)
_TEST_FILENAME = re.compile(
    r"(?:^test_.*\.py$|.*_test\.py$|.*\.test\.[^.]+$|.*\.spec\.[^.]+$)",
    re.IGNORECASE,
)


def _is_root(path: str) -> bool:
    return "/" not in path and "\\" not in path


def health_from_inventory(inventory: Iterable[dict[str, Any]] | None) -> HealthInventory:
    """Build the fixed health checklist exclusively from recursive inventory names."""
    if inventory is None:
        return HealthInventory(
            readme=NOT_FOUND,
            license=NOT_FOUND,
            ci=NOT_FOUND,
            tests=NOT_FOUND,
            dependency_manifest=NOT_FOUND,
        )

    paths: list[str] = []
    for entry in inventory:
        if not isinstance(entry, dict):
            continue
        path = entry.get("path")
        if isinstance(path, str) and path:
            paths.append(path.replace("\\", "/").strip("/"))

    health = HealthInventory()
    readme_paths = [
        path
        for path in paths
        if _is_root(path) and _README_NAMES.fullmatch(path.rsplit("/", 1)[-1])
    ]
    health.readme = "present" if readme_paths else "missing"

    license_paths = [
        path
        for path in paths
        if _is_root(path) and _LICENSE_NAMES.fullmatch(path.rsplit("/", 1)[-1])
    ]
    health.license = "present" if license_paths else "missing"

    ci_paths = [
        path
        for path in paths
        if path.lower().startswith(".github/workflows/")
        and path.lower().endswith((".yml", ".yaml"))
    ]
    health.ci = "present" if ci_paths else "missing"

    test_paths = [
        path
        for path in paths
        if _TEST_FILE.search(path) or _TEST_FILENAME.fullmatch(path.rsplit("/", 1)[-1])
    ]
    health.tests = "present" if test_paths else "missing"

    manifest_paths = [
        path
        for path in paths
        if _is_root(path) and path.lower() in {"requirements.txt", "package.json"}
    ]
    health.dependency_manifest = "present" if manifest_paths else "missing"
    return health


class SnapshotCollector:
    """Coordinates bounded REST payloads into a normalized snapshot."""

    def __init__(self, client: Any) -> None:
        self.client = client

    def collect(self, owner: str, repo: str) -> Snapshot:
        """Collect metadata, inventory, optional activity, and README text."""
        metadata = self.client.get_repository(owner, repo)
        if not isinstance(metadata, dict):
            return Snapshot(metadata={}, health=health_from_inventory(None), empty=True,
                            warnings=["Repository metadata was invalid"])

        size = metadata.get("size")
        default_branch = metadata.get("default_branch")
        default_branch_sha = metadata.get("default_branch_sha")
        empty = size == 0 or not isinstance(default_branch, str) or not default_branch

        if empty:
            return Snapshot(
                metadata=metadata,
                health=health_from_inventory(None),
                empty=True,
                warnings=["Repository is empty"],
            )

        inventory_payload: dict[str, Any] | None = None
        inventory_entries: list[dict[str, Any]] | None = None
        inventory_warnings: list[str] = []
        ref = default_branch_sha if isinstance(default_branch_sha, str) and default_branch_sha else default_branch

        try:
            inventory_payload = self.client.get_inventory(owner, repo, ref)
            if not isinstance(inventory_payload, dict):
                raise OptionalDataError("GitHub inventory payload is invalid")
            tree = inventory_payload.get("tree")
            if not isinstance(tree, list) or any(not isinstance(item, dict) for item in tree):
                raise OptionalDataError("GitHub inventory payload is malformed")
            inventory_entries = tree
        except OptionalDataError as error:
            inventory_warnings.append("Recursive inventory unavailable")

        if inventory_entries is None:
            health = health_from_inventory(None)
        else:
            health = health_from_inventory(inventory_entries)

        snapshot = Snapshot(
            metadata=metadata,
            health=health,
            sensitive_file_count=(
                count_sensitive_files(
                    [
                        entry.get("path")
                        for entry in inventory_entries
                        if isinstance(entry, dict)
                        and isinstance(entry.get("path"), str)
                    ]
                )
                if inventory_entries is not None
                else 0
            ),
            warnings=inventory_warnings,
        )

        if snapshot.sensitive_file_count:
            snapshot.warnings.append(
                f"Sensitive-looking inventory files: {snapshot.sensitive_file_count}"
            )

        try:
            snapshot.release = self.client.get_release(owner, repo)
            if not isinstance(snapshot.release, dict):
                snapshot.release = None
                snapshot.warnings.append("Latest release payload is invalid")
        except OptionalDataError:
            snapshot.release = None
            snapshot.warnings.append("Latest release is unavailable")

        try:
            commits = self.client.get_commits(owner, repo)
            snapshot.commits = commits if isinstance(commits, list) else []
            if not isinstance(commits, list):
                snapshot.warnings.append("Commits payload is invalid")
        except OptionalDataError:
            snapshot.commits = []
            snapshot.warnings.append("Recent commits are unavailable")

        if inventory_entries is not None:
            try:
                readme_text = self.client.get_readme(owner, repo, default_branch)
                snapshot.readme = (
                    readme_excerpt(readme_text)
                    if isinstance(readme_text, str)
                    else ""
                )
            except OptionalDataError:
                snapshot.warnings.append("README text is unavailable")

        return snapshot
