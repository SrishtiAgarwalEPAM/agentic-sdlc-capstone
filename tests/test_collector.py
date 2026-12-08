"""T-5 snapshot collector tests (FR-5, FR-6, FR-8, FR-9, FR-11, FR-16)."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

from repodoc.collector import SnapshotCollector
from repodoc.errors import NetworkError, OptionalDataError, RepositoryUnavailableError


def test_collector_coordinates_metadata_inventory_release_commits_and_readme() -> None:
    """Available repository data is collected into a normalized snapshot."""
    client = Mock()
    client.get_repository.return_value = {
        "full_name": "owner/repo",
        "default_branch": "main",
        "default_branch_sha": "abc123",
        "archived": False,
        "fork": False,
        "size": 10,
    }
    client.get_inventory.return_value = {
        "truncated": False,
        "tree": [
            {"path": "README.md", "type": "blob"},
            {"path": "LICENSE", "type": "blob"},
            {"path": ".github/workflows/check.yml", "type": "blob"},
            {"path": "tests/test_main.py", "type": "blob"},
            {"path": "requirements.txt", "type": "blob"},
            {"path": "config.pem", "type": "blob"},
        ],
    }
    client.get_release.return_value = {"tag_name": "v1"}
    client.get_commits.return_value = [{"sha": "def"}]
    client.get_readme.return_value = "A README"

    snapshot = SnapshotCollector(client).collect("owner", "repo")

    assert snapshot.metadata["full_name"] == "owner/repo"
    assert snapshot.readme == "A README"
    assert snapshot.release == {"tag_name": "v1"}
    assert snapshot.commits == [{"sha": "def"}]
    assert snapshot.health.readme == "present"
    assert snapshot.health.license == "present"
    assert snapshot.health.ci == "present"
    assert snapshot.health.tests == "present"
    assert snapshot.health.dependency_manifest == "present"
    assert snapshot.sensitive_file_count == 1


def test_collector_optional_failures_remain_success_data() -> None:
    """Optional endpoint failures are warnings and unavailable values are Not Found."""
    client = Mock()
    client.get_repository.return_value = {
        "default_branch": "main",
        "default_branch_sha": "abc",
        "size": 1,
    }
    client.get_inventory.side_effect = OptionalDataError("missing")
    client.get_release.side_effect = OptionalDataError("missing")
    client.get_commits.side_effect = OptionalDataError("missing")
    client.get_readme.side_effect = OptionalDataError("missing")

    snapshot = SnapshotCollector(client).collect("owner", "repo")

    assert snapshot.release is None
    assert snapshot.commits == []
    assert snapshot.readme == ""
    assert snapshot.health.readme == "Not Found"
    assert snapshot.warnings


def test_collector_malformed_inventory_marks_health_not_found() -> None:
    """Malformed inventory payloads do not crash collection or health detection."""
    client = Mock()
    client.get_repository.return_value = {
        "default_branch": "main",
        "default_branch_sha": "abc",
        "size": 1,
    }
    client.get_inventory.return_value = {"tree": "invalid"}
    client.get_release.return_value = {}
    client.get_commits.return_value = []
    client.get_readme.return_value = ""

    snapshot = SnapshotCollector(client).collect("owner", "repo")

    assert snapshot.health.readme == "Not Found"
    assert snapshot.health.dependency_manifest == "Not Found"
    assert any("inventory" in warning.lower() for warning in snapshot.warnings)


def test_collector_repository_failure_is_fatal() -> None:
    """Repository metadata is the fatal collection boundary."""
    client = Mock()
    client.get_repository.side_effect = RepositoryUnavailableError("missing")

    with pytest.raises(RepositoryUnavailableError):
        SnapshotCollector(client).collect("owner", "repo")


def test_collector_rate_limit_and_network_failures_are_fatal() -> None:
    """Rate-limit and network outcomes remain fatal to the collector caller."""
    client = Mock()
    from repodoc.errors import RateLimitError

    client.get_repository.side_effect = RateLimitError(reset="123")
    with pytest.raises(RateLimitError):
        SnapshotCollector(client).collect("owner", "repo")

    client.get_repository.side_effect = NetworkError("down")
    with pytest.raises(NetworkError):
        SnapshotCollector(client).collect("owner", "repo")
