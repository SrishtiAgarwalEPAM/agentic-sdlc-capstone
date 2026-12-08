"""T-2 validation tests (FR-2, FR-10, AC-3, AC-8)."""

from __future__ import annotations

import pytest
from pathlib import Path

from repodoc.cli import (
    validate_max_deps,
    validate_output_path,
    validate_repository_slug,
    validate_slug,
)


@pytest.mark.parametrize(
    "slug",
    ["owner", "/repo", "owner/", "owner/repo/extra", "owner repo/name", "../repo"],
)
def test_malformed_slug_is_rejected_without_http(slug: str) -> None:
    """Malformed repository slugs are rejected before HTTP."""
    assert validate_slug(slug) is False


def test_well_formed_slug_is_accepted() -> None:
    """A single owner/name slug is valid."""
    assert validate_slug("owner/repository") is True


@pytest.mark.parametrize("maximum", [0, -1, -20])
def test_non_positive_max_deps_is_rejected_before_http(maximum: int) -> None:
    """Zero and negative dependency limits are rejected before HTTP."""
    assert validate_max_deps(maximum) is False


def test_positive_max_deps_is_accepted() -> None:
    """A positive dependency limit is accepted."""
    assert validate_max_deps(20) is True


@pytest.mark.parametrize("slug", [None, 42, "../repo", "a" * 40 + "/repo", "owner/" + "b" * 101])
def test_out_of_domain_slug_is_rejected(slug: object) -> None:
    """Non-string, dot-relative, or oversized slugs are rejected."""
    assert validate_slug(slug) is False


def test_repository_slug_alias_and_output_validation() -> None:
    """Public validation helpers handle their supported inputs."""
    assert validate_repository_slug("owner/repo") is True
    assert validate_output_path(Path("report.md")) is True
    assert validate_output_path("bad\x00path") is False
    assert validate_output_path(None) is False


@pytest.mark.parametrize("maximum", [True, None, "20", 1.5])
def test_max_deps_requires_an_integer(maximum: object) -> None:
    """Dependency limits are not accepted from boolean or other types."""
    assert validate_max_deps(maximum) is False
