"""T-7 release normalization tests (FR-9, FR-16, AC-14)."""

from __future__ import annotations

from repodoc.activity import normalize_release, normalize_release_with_warnings


def test_present_release_is_normalized() -> None:
    """Release fields use stable keys and normalized UTC dates."""
    release = normalize_release({
        "tag_name": "v1",
        "name": "Version 1",
        "published_at": "2025-03-01T12:30:45+02:00",
        "html_url": "https://example.invalid/v1",
    })

    assert release == {
        "tag": "v1",
        "name": "Version 1",
        "date": "2025-03-01T10:30:45Z",
        "url": "https://example.invalid/v1",
    }


def test_unavailable_release_emits_one_warning() -> None:
    """Unavailable optional release payloads return Not Found values and one warning."""
    release, warnings = normalize_release_with_warnings({"tag_name": "v1"})

    assert release["tag"] == "v1"
    assert release["name"] == "Not Found"
    assert len(warnings) == 1
