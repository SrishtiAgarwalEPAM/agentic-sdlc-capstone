"""Deterministic normalization for release and recent-commit activity."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any


NOT_FOUND = "Not Found"


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) and value.strip() else NOT_FOUND


def _utc_date(value: Any) -> str:
    """Normalize an ISO-8601 timestamp to canonical UTC text."""
    if not isinstance(value, str) or not value.strip():
        return NOT_FOUND
    text = value.strip()
    try:
        parsed = datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text)
    except ValueError:
        return NOT_FOUND
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    parsed = parsed.astimezone(timezone.utc)
    rendered = parsed.isoformat(timespec="seconds").replace("+00:00", "Z")
    return rendered


def normalize_release(payload: Any) -> dict[str, str]:
    """Normalize optional release fields and use Not Found for unavailable values."""
    if not isinstance(payload, Mapping):
        payload = {}
    tag = _text(payload.get("tag_name"))
    name = _text(payload.get("name"))
    date = _utc_date(payload.get("published_at") or payload.get("created_at"))
    url = _text(payload.get("html_url"))
    return {"tag": tag, "name": name, "date": date, "url": url}


def normalize_release_with_warnings(payload: Any) -> tuple[dict[str, str], list[str]]:
    """Normalize a release and return at most one warning for unavailable fields."""
    release = normalize_release(payload)
    unavailable = any(value == NOT_FOUND for value in release.values())
    warnings = ["Latest release payload has unavailable fields"] if unavailable else []
    return release, warnings


def normalize_latest_release(payload: Any) -> dict[str, str]:
    """Compatibility name for release normalization."""
    return normalize_release(payload)


def _commit_date(commit: Mapping[str, Any], top: Mapping[str, Any]) -> str:
    candidates: list[Any] = []
    nested = commit.get("author")
    if isinstance(nested, Mapping):
        candidates.append(nested.get("date"))
    nested = commit.get("committer")
    if isinstance(nested, Mapping):
        candidates.append(nested.get("date"))
    candidates.append(top.get("date"))
    for candidate in candidates:
        normalized = _utc_date(candidate)
        if normalized != NOT_FOUND:
            return normalized
    return NOT_FOUND


def _commit_author(commit: Mapping[str, Any], top: Mapping[str, Any]) -> str:
    nested_author = commit.get("author")
    if isinstance(nested_author, Mapping):
        name = _text(nested_author.get("name"))
        if name != NOT_FOUND:
            return name
    top_author = top.get("author")
    if isinstance(top_author, Mapping):
        name = _text(top_author.get("name"))
        if name != NOT_FOUND:
            return name
        login = _text(top_author.get("login"))
        if login != NOT_FOUND:
            return login
    login = _text(top.get("login"))
    return login


def normalize_commits(payload: Any) -> list[dict[str, str]]:
    """Return at most five commits in deterministic activity order."""
    normalized, _warnings = normalize_commits_with_warnings(payload)
    return normalized


def normalize_commits_with_warnings(
    payload: Any,
) -> tuple[list[dict[str, str]], list[str]]:
    """Normalize commits and emit one warning for unavailable payload fields."""
    if not isinstance(payload, list):
        return [], ["Recent commits payload has unavailable fields"]

    entries: list[dict[str, str]] = []
    unavailable = False
    for top in payload:
        if not isinstance(top, Mapping):
            unavailable = True
            top = {}
        commit = top.get("commit")
        if not isinstance(commit, Mapping):
            unavailable = True
            commit = {}

        sha = _text(top.get("sha"))
        date = _commit_date(commit, top)
        author = _commit_author(commit, top)
        message = _text(commit.get("message"))
        if sha == NOT_FOUND or date == NOT_FOUND or author == NOT_FOUND or message == NOT_FOUND:
            unavailable = True
        entries.append({"sha": sha, "date": date, "author": author, "message": message})

    def sort_key(entry: dict[str, str]) -> tuple[Any, ...]:
        date = entry["date"]
        if date == NOT_FOUND:
            return (1, "", entry["author"].casefold(), entry["message"], entry["sha"])
        try:
            instant = datetime.fromisoformat(date[:-1] + "+00:00")
        except ValueError:
            instant = datetime.min.replace(tzinfo=timezone.utc)
        return (0, -instant.timestamp(), entry["author"].casefold(), entry["message"], entry["sha"])

    entries.sort(key=sort_key)
    entries = entries[:5]
    warnings = ["Recent commits payload has unavailable fields"] if unavailable else []
    return entries, warnings


def normalize_commit_activity(payload: Any) -> tuple[list[dict[str, str]], list[str]]:
    """Compatibility name for commit normalization with warnings."""
    return normalize_commits_with_warnings(payload)
