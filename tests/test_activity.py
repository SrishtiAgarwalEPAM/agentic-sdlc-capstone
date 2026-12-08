"""T-7 activity normalization tests (FR-9, FR-11, FR-13, AC-4, AC-14, AC-15)."""

from __future__ import annotations

from repodoc.activity import normalize_commits, normalize_release


def test_normalize_release_present_fields() -> None:
    """A present release is normalized without fabrication."""
    release = normalize_release({
        "tag_name": "v2.0.0",
        "name": "Second release",
        "published_at": "2025-01-02T03:04:05Z",
        "html_url": "https://example.invalid/release",
    })

    assert release["tag"] == "v2.0.0"
    assert release["name"] == "Second release"
    assert release["date"] == "2025-01-02T03:04:05Z"
    assert release["url"] == "https://example.invalid/release"


def test_normalize_release_missing_payload_is_not_found() -> None:
    """Missing release fields normalize to Not Found and never leak payload text."""
    release = normalize_release(None)

    assert release["tag"] == "Not Found"
    assert release["name"] == "Not Found"
    assert release["date"] == "Not Found"
    assert release["url"] == "Not Found"
