"""T-8 deterministic Markdown rendering tests (FR-5 through FR-13, AC-15)."""

from __future__ import annotations

from repodoc.models import HealthInventory, Snapshot
from repodoc.render import render_markdown


def test_fixed_section_order_and_no_timestamp() -> None:
    """AC-15: required sections render in a fixed order without timestamps."""
    snapshot = Snapshot(
        metadata={
            "full_name": "owner/repo",
            "description": "Example repository",
            "html_url": "https://example.invalid/owner/repo",
            "archived": True,
            "fork": False,
        },
        health=HealthInventory(
            readme="present",
            license="missing",
            ci="present",
            tests="Not Found",
            dependency_manifest="present",
        ),
        readme="A safe README paragraph.",
        release={"tag": "v1", "name": "Release 1", "date": "2025-01-01T00:00:00Z", "url": "https://example.invalid/release"},
        commits=[{"date": "2025-01-02T00:00:00Z", "author": "Amy", "message": "Fix bug"}],
        warnings=["README text is unavailable"],
    )

    text = render_markdown(snapshot, ["requests", "pytest"])
    headings = [
        "## Repository Overview",
        "## README",
        "## Health Checklist",
        "## Latest Release",
        "## Direct Dependencies",
        "## Recent Activity",
        "## Warnings",
    ]
    positions = [text.index(heading) for heading in headings]

    assert positions == sorted(positions)
    assert "2026-" not in text
    assert "requests" in text
    assert "pytest" in text
    assert text.count("## Warnings") == 1


def test_empty_and_missing_values_are_not_found() -> None:
    """FR-16/AC-13: unavailable snapshot values render as Not Found."""
    snapshot = Snapshot(
        metadata={"full_name": "owner/empty"},
        health=HealthInventory(
            readme="Not Found",
            license="Not Found",
            ci="Not Found",
            tests="Not Found",
            dependency_manifest="Not Found",
        ),
        empty=True,
    )

    text = render_markdown(snapshot, [])

    assert "README: Not Found" in text
    assert "Latest Release" in text
    assert "Not Found" in text


def test_dict_snapshot_and_alias_renderers_are_supported() -> None:
    """Mapping snapshots and compatibility names render without timestamp or aliases."""
    from repodoc.render import render_report, render_snapshot

    snapshot = {
        "metadata": {"name": "repo", "description": "", "html_url": ""},
        "health": {
            "readme": "missing",
            "license": "missing",
            "ci": "missing",
            "tests": "missing",
            "dependency_manifest": "missing",
        },
        "readme": "",
        "release": {"tag_name": "v2", "html_url": "https://example.invalid/v2"},
        "commits": [None],
        "warnings": "invalid warning container",
    }

    text = render_snapshot(snapshot, [None, "", "Zeta", "alpha", "Zeta"], 2)
    alias_text = render_report(snapshot)

    assert "- Repository: repo" in text
    assert "- alpha" in text
    assert "- Zeta" in text
    assert "## Warnings\nNone" in text
    assert "Tag: v2" in text
    assert "## Repository Overview" in alias_text
