"""T-7 commit normalization tests (FR-11, FR-13, AC-15)."""

from __future__ import annotations

from repodoc.activity import normalize_commits, normalize_commits_with_warnings


def test_commits_sorted_by_valid_date_author_message_and_sha() -> None:
    """Valid commits are newest-first and tie-break deterministically."""
    commits = [
        {"sha": "bbb", "commit": {"author": {"name": "Amy", "date": "2025-01-01T10:00:00Z"}, "message": "Fix"}},
        {"sha": "aaa", "commit": {"author": {"name": "Amy", "date": "2025-01-01T10:00:00Z"}, "message": "Fix"}},
        {"sha": "ccc", "commit": {"author": {"name": "Bob", "date": "2025-01-02T10:00:00+00:00"}, "message": "Add"}},
    ]

    normalized = normalize_commits(commits)

    assert [item["sha"] for item in normalized] == ["ccc", "aaa", "bbb"]
    assert normalized[0]["date"] == "2025-01-02T10:00:00Z"
    assert normalized[1]["author"] == "Amy"


def test_missing_and_invalid_dates_sort_after_valid_dates() -> None:
    """Missing or invalid dates remain available at the tail in tie order."""
    commits = [
        {"sha": "valid", "commit": {"author": {"name": "Zoe", "date": "2024-01-01T00:00:00Z"}, "message": "Old"}},
        {"sha": "missing", "commit": {"author": {"name": "Amy"}, "message": "Missing"}},
        {"sha": "bad", "commit": {"author": {"name": "Amy", "date": "not-a-date"}, "message": "Bad"}},
    ]

    normalized = normalize_commits(commits)

    assert [item["sha"] for item in normalized] == ["valid", "bad", "missing"]


def test_commit_payload_unavailable_fields_emit_one_warning() -> None:
    """One warning covers unavailable commit payload fields."""
    normalized, warnings = normalize_commits_with_warnings([
        {"sha": "abc", "commit": {"message": None}}
    ])

    assert len(normalized) == 1
    assert normalized[0]["date"] == "Not Found"
    assert normalized[0]["author"] == "Not Found"
    assert normalized[0]["message"] == "Not Found"
    assert len(warnings) == 1


def test_commits_are_capped_at_five() -> None:
    """Recent activity never exceeds five entries."""
    commits = [
        {"sha": str(index), "commit": {"author": {"name": "A"}, "message": "M", "committer": {"date": f"2025-01-0{index + 1}T00:00:00Z"}}}
        for index in range(7)
    ]

    assert len(normalize_commits(commits)) == 5
