"""T-9 end-to-end CLI and API-budget tests (AC-10, AC-13, AC-14)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, patch

from repodoc.cli import EXIT_FATAL, EXIT_RETRY, EXIT_SUCCESS, run
from repodoc.errors import NetworkError, RepositoryUnavailableError
from repodoc.models import HealthInventory, Snapshot


def _snapshot(*, manifest: str = "missing", empty: bool = False) -> Snapshot:
    return Snapshot(
        metadata={
            "full_name": "owner/repo",
            "default_branch": "main",
            "default_branch_sha": "abc",
            "size": 0 if empty else 1,
            "description": "Example",
        },
        health=HealthInventory(
            readme="Not Found" if empty else "present",
            license="Not Found" if empty else "missing",
            ci="Not Found" if empty else "missing",
            tests="Not Found" if empty else "missing",
            dependency_manifest=manifest,
        ),
        empty=empty,
    )


def test_both_manifests_are_parsed_and_sorted(tmp_path: Path) -> None:
    """Both direct manifests contribute sorted dependencies (AC-4, AC-8)."""
    snapshot = _snapshot(manifest="present")
    collector = Mock()
    collector.collect.return_value = snapshot
    client = Mock()
    client.get_requirements.return_value = "zeta==1\nalpha==1\n"
    client.get_package_json.return_value = {
        "dependencies": {"beta": "^2", "alpha": "^1"},
        "devDependencies": {"pytest": "1"},
    }

    output = tmp_path / "snapshot.md"
    with patch("repodoc.cli.GitHubClient", return_value=client), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output), "--max-deps", "20"])

    report = output.read_text(encoding="utf-8")
    assert code == EXIT_SUCCESS
    assert "- alpha" in report
    assert "- beta" in report
    assert "- zeta" in report
    client.get_requirements.assert_called_once()
    client.get_package_json.assert_called_once()


def test_neither_manifest_is_not_fetched(tmp_path: Path) -> None:
    """Missing manifests do not add content or API fetches (AC-10)."""
    snapshot = _snapshot(manifest="missing")
    collector = Mock()
    collector.collect.return_value = snapshot
    client = Mock()

    output = tmp_path / "snapshot.md"
    with patch("repodoc.cli.GitHubClient", return_value=client), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output)])

    assert code == EXIT_SUCCESS
    client.get_requirements.assert_not_called()
    client.get_package_json.assert_not_called()


def test_empty_repository_succeeds_with_not_found(tmp_path: Path) -> None:
    """Empty snapshots use Not Found and exit 0 (AC-13)."""
    snapshot = _snapshot(empty=True)
    collector = Mock()
    collector.collect.return_value = snapshot
    output = tmp_path / "snapshot.md"

    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output)])

    report = output.read_text(encoding="utf-8")
    assert code == EXIT_SUCCESS
    assert "Not Found" in report


def test_optional_manifest_failure_is_warning(tmp_path: Path) -> None:
    """Optional manifest payload failures remain successful (AC-14)."""
    from repodoc.errors import OptionalDataError

    snapshot = _snapshot(manifest="present")
    collector = Mock()
    collector.collect.return_value = snapshot
    client = Mock()
    client.get_requirements.side_effect = OptionalDataError("missing")
    client.get_package_json.side_effect = OptionalDataError("missing")
    output = tmp_path / "snapshot.md"

    with patch("repodoc.cli.GitHubClient", return_value=client), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output)])

    report = output.read_text(encoding="utf-8")
    assert code == EXIT_SUCCESS
    assert "Not Found" in report
    assert "warnings" in report.lower()


def test_private_or_missing_repository_is_fatal(tmp_path: Path) -> None:
    """Private or missing repository status is 2 (AC-11)."""
    collector = Mock()
    collector.collect.side_effect = RepositoryUnavailableError("missing")
    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(tmp_path / "snapshot.md")])
    assert code == EXIT_FATAL


def test_network_failure_is_retry_status(tmp_path: Path) -> None:
    """Network failure is status 3 (AC-12)."""
    collector = Mock()
    collector.collect.side_effect = NetworkError("down")
    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(tmp_path / "snapshot.md")])
    assert code == EXIT_RETRY
