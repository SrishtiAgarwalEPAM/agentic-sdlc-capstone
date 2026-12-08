"""Deterministic Markdown rendering for normalized repository snapshots."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .models import NOT_FOUND, Snapshot


def _text(value: Any, fallback: str = NOT_FOUND) -> str:
    return value.strip() if isinstance(value, str) and value.strip() else fallback


def _metadata(snapshot: Any) -> Mapping[str, Any]:
    metadata = getattr(snapshot, "metadata", None)
    if isinstance(metadata, Mapping):
        return metadata
    if isinstance(snapshot, Mapping):
        value = snapshot.get("metadata")
        if isinstance(value, Mapping):
            return value
    return {}


def _health(snapshot: Any) -> Mapping[str, str]:
    health = getattr(snapshot, "health", None)
    if isinstance(health, Mapping):
        return health
    if isinstance(snapshot, Mapping):
        value = snapshot.get("health")
        if isinstance(value, Mapping):
            return value
    if health is not None:
        return {
            "readme": getattr(health, "readme", NOT_FOUND),
            "license": getattr(health, "license", NOT_FOUND),
            "ci": getattr(health, "ci", NOT_FOUND),
            "tests": getattr(health, "tests", NOT_FOUND),
            "dependency_manifest": getattr(
                health, "dependency_manifest", getattr(health, "manifest", NOT_FOUND)
            ),
        }
    return {}


def _value(snapshot: Any, name: str, default: Any = None) -> Any:
    value = getattr(snapshot, name, default)
    if isinstance(snapshot, Mapping):
        value = snapshot.get(name, default)
    return value


def render_markdown(
    snapshot: Snapshot | Mapping[str, Any],
    dependencies: Sequence[str] | None = None,
    max_deps: int = 20,
) -> str:
    """Render a complete report in the fixed section order."""
    metadata = _metadata(snapshot)
    health = _health(snapshot)

    full_name = _text(
        metadata.get("full_name") or metadata.get("name"),
        "Not Found",
    )
    description = _text(metadata.get("description"), "Not Found")
    url = _text(metadata.get("html_url"), "Not Found")

    lines = [
        "# Repository Snapshot",
        "",
        "## Repository Overview",
        f"- Repository: {full_name}",
        f"- Description: {description}",
        f"- URL: {url}",
    ]
    if metadata.get("archived"):
        lines.append("- Archived: yes")
    if metadata.get("fork"):
        lines.append("- Fork: yes")

    readme = _text(_value(snapshot, "readme", ""), "")
    lines.extend(["", "## README", readme if readme else "Not Found"])

    lines.extend(["", "## Health Checklist"])
    for label, key in (
        ("README", "readme"),
        ("License", "license"),
        ("CI", "ci"),
        ("Tests", "tests"),
        ("Dependency manifest", "dependency_manifest"),
    ):
        state = _text(health.get(key), "Not Found")
        lines.append(f"- {label}: {state}")

    release = _value(snapshot, "release", None)
    lines.extend(["", "## Latest Release"])
    if isinstance(release, Mapping):
        tag = _text(release.get("tag") or release.get("tag_name"), "Not Found")
        name = _text(release.get("name"), "Not Found")
        date = _text(release.get("date") or release.get("published_at"), "Not Found")
        release_url = _text(release.get("url") or release.get("html_url"), "Not Found")
        lines.extend([
            f"- Tag: {tag}",
            f"- Name: {name}",
            f"- Date: {date}",
            f"- URL: {release_url}",
        ])
    else:
        lines.append("Not Found")

    maximum = max_deps if isinstance(max_deps, int) and not isinstance(max_deps, bool) and max_deps > 0 else 20
    names: list[str] = []
    if isinstance(dependencies, Sequence) and not isinstance(dependencies, (str, bytes)):
        seen: set[str] = set()
        for name in dependencies:
            if isinstance(name, str) and name.strip():
                normalized = name.strip()
                key = normalized.casefold()
                if key not in seen:
                    seen.add(key)
                    names.append(normalized)
    names.sort(key=lambda name: (name.casefold(), name))
    names = names[:maximum]

    lines.extend(["", "## Direct Dependencies"])
    if names:
        lines.extend(f"- {name}" for name in names)
    else:
        lines.append("Not Found")

    commits = _value(snapshot, "commits", [])
    lines.extend(["", "## Recent Activity"])
    if isinstance(commits, list) and commits:
        for commit in commits[:5]:
            if not isinstance(commit, Mapping):
                continue
            date = _text(commit.get("date"), "Not Found")
            author = _text(commit.get("author"), "Not Found")
            message = _text(commit.get("message"), "Not Found")
            lines.append(f"- {date} — {author} — {message}")
    else:
        lines.append("Not Found")

    warnings = _value(snapshot, "warnings", [])
    lines.extend(["", "## Warnings"])
    if isinstance(warnings, Sequence) and not isinstance(warnings, (str, bytes)):
        rendered_warnings = [
            warning.strip()
            for warning in warnings
            if isinstance(warning, str) and warning.strip()
        ]
        if rendered_warnings:
            lines.extend(f"- {warning}" for warning in rendered_warnings)
        else:
            lines.append("None")
    else:
        lines.append("None")

    return "\n".join(lines).rstrip() + "\n"


def render_snapshot(
    snapshot: Snapshot | Mapping[str, Any],
    dependencies: Sequence[str] | None = None,
    max_deps: int = 20,
) -> str:
    """Compatibility alias for snapshot rendering."""
    return render_markdown(snapshot, dependencies, max_deps)


def render_report(
    snapshot: Snapshot | Mapping[str, Any],
    dependencies: Sequence[str] | None = None,
    max_deps: int = 20,
) -> str:
    """Compatibility alias for report rendering."""
    return render_markdown(snapshot, dependencies, max_deps)
