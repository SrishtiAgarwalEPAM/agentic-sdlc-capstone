"""T-6 direct dependency parsing tests (FR-10, NFR-4, AC-8, AC-14)."""

from __future__ import annotations

import pytest

from repodoc.manifests import (
    parse_package_json,
    parse_requirements,
    parse_dependencies,
)


def test_requirements_are_sorted_deduplicated_and_capped() -> None:
    """Requirements lines yield sorted direct runtime names."""
    text = "requests>=2\nFlask==3\nrequests\npytest==8\n"

    assert parse_requirements(text, maximum=3) == ["Flask", "pytest", "requests"]


def test_requirements_exclude_options_comments_and_empty_lines() -> None:
    """Only installable requirement names are extracted."""
    text = "# comment\n\n-r other.txt\n--index-url https://example.invalid\npkg[extra]>=1\n"

    assert parse_requirements(text) == ["pkg"]


def test_package_json_runtime_dependencies_exclude_dev_dependencies() -> None:
    """Only package.json dependencies are returned."""
    payload = {
        "dependencies": {"zod": "^3", "react": "^19"},
        "devDependencies": {"vite": "^7", "typescript": "^5"},
    }

    assert parse_package_json(payload) == ["react", "zod"]


def test_combined_dependencies_use_default_limit() -> None:
    """Combined manifests de-duplicate and default to 20 entries."""
    requirements = "\n".join(f"package{i}" for i in range(25))
    package = {"dependencies": {f"package{i}": "*" for i in range(10, 30)}}

    dependencies, warnings = parse_dependencies(requirements, package)

    assert len(dependencies) == 20
    assert dependencies == sorted(dependencies)
    assert warnings == []


@pytest.mark.parametrize("maximum", [0, -1, True, 1.5])
def test_manifest_parser_rejects_non_positive_or_invalid_caps(maximum: object) -> None:
    """Invalid caps cannot produce an unbounded dependency list."""
    with pytest.raises(ValueError):
        parse_requirements("requests\n", maximum=maximum)  # type: ignore[arg-type]


def test_malformed_requirements_and_package_json_add_warnings() -> None:
    """Malformed manifest text is non-fatal and reported as a warning."""
    dependencies, warnings = parse_dependencies("{not json", "{broken")

    assert dependencies == []
    assert len(warnings) == 2
    assert all("Not Found" in warning or "malformed" in warning.lower() for warning in warnings)


def test_missing_manifest_values_are_not_found() -> None:
    """Absent manifests return no dependencies and a Not Found warning."""
    dependencies, warnings = parse_dependencies(None, None)

    assert dependencies == []
    assert warnings
