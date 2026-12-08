"""T-5 empty-repository tests (FR-16, AC-13)."""

from __future__ import annotations

from unittest.mock import Mock

from repodoc.collector import SnapshotCollector


def test_empty_size_repository_skips_inventory_and_uses_not_found_health() -> None:
    """An empty repository is successful data with Not Found health states."""
    client = Mock()
    client.get_repository.return_value = {
        "full_name": "owner/repo",
        "size": 0,
        "default_branch": None,
    }
    client.get_release.return_value = {}
    client.get_commits.return_value = []
    client.get_readme.side_effect = AssertionError("README must not be fetched")

    snapshot = SnapshotCollector(client).collect("owner", "repo")

    client.get_inventory.assert_not_called()
    client.get_readme.assert_not_called()
    assert snapshot.empty is True
    assert snapshot.health.readme == "Not Found"
    assert snapshot.health.license == "Not Found"
    assert snapshot.health.ci == "Not Found"
    assert snapshot.health.tests == "Not Found"
    assert snapshot.health.dependency_manifest == "Not Found"
