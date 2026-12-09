"""T-9 CLI orchestration integration tests (FR-1, FR-14, FR-15)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, patch

from repodoc.cli import EXIT_FATAL, EXIT_RETRY, EXIT_SUCCESS, run
from repodoc.models import HealthInventory, Snapshot


def _snapshot() -> Snapshot:
    return Snapshot(
        metadata={
            "full_name": "owner/repo",
            "description": "Example",
            "html_url": "https://example.invalid/owner/repo",
            "default_branch": "main",
            "default_branch_sha": "abc",
            "size": 1,
        },
        health=HealthInventory(
            readme="present",
            license="missing",
            ci="missing",
            tests="missing",
            dependency_manifest="missing",
        ),
        readme="Safe README",
        release={"tag_name": "v1", "published_at": "2024-01-01T00:00:00Z"},
        commits=[{
            "sha": "def",
            "commit": {"author": {"date": "2024-01-02T00:00:00Z"}, "message": "Change"},
        }],
    )


def test_run_writes_full_report_and_is_silent(tmp_path: Path, capsys) -> None:
    """A valid invocation collects, renders, and writes a report (AC-1)."""
    output = tmp_path / "snapshot.md"
    collector = Mock()
    collector.collect.return_value = _snapshot()
    client = Mock()

    with patch("repodoc.cli.GitHubClient", return_value=client), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output), "--max-deps", "20"])

    captured = capsys.readouterr()
    assert code == EXIT_SUCCESS
    assert output.is_file()
    assert "Repository Snapshot" in output.read_text(encoding="utf-8")
    assert captured.out == ""
    collector.collect.assert_called_once_with("owner", "repo")


def test_run_maps_repository_unavailable_to_fatal(tmp_path: Path) -> None:
    """Repository metadata failure returns 2 without writing (AC-11)."""
    from repodoc.errors import RepositoryUnavailableError

    collector = Mock()
    collector.collect.side_effect = RepositoryUnavailableError("missing")
    output = tmp_path / "snapshot.md"

    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(output)])

    assert code == EXIT_FATAL
    assert not output.exists()


def test_run_maps_rate_limit_to_retry_status(tmp_path: Path, capsys) -> None:
    """Rate-limit failure is retry status 3 and emits safe timing guidance (AC-12)."""
    from repodoc.errors import RateLimitError

    collector = Mock()
    collector.collect.side_effect = RateLimitError(reset="2000000000")
    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(tmp_path / "snapshot.md")])

    captured = capsys.readouterr()
    assert code == EXIT_RETRY
    assert "retry" in captured.err.casefold()
    assert "2000000000" not in captured.err


def test_run_maps_network_failure_to_retry_status(tmp_path: Path) -> None:
    """Network failure is retry status 3 (AC-12)."""
    from repodoc.errors import NetworkError

    collector = Mock()
    collector.collect.side_effect = NetworkError("network detail")
    with patch("repodoc.cli.GitHubClient", return_value=Mock()), patch(
        "repodoc.cli.SnapshotCollector", return_value=collector
    ):
        code = run(["owner/repo", "--output", str(tmp_path / "snapshot.md")])

    assert code == EXIT_RETRY
