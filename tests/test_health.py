"""T-5 health inventory tests (FR-8, AC-7)."""

from __future__ import annotations

from repodoc.collector import health_from_inventory


def test_health_contract_present_missing_and_not_found_states() -> None:
    """The fixed inventory health contract distinguishes present and missing paths."""
    health = health_from_inventory(
        [
            {"path": "readme.markdown", "type": "blob"},
            {"path": "license.MIT", "type": "blob"},
            {"path": ".github/workflows/build.yaml", "type": "blob"},
            {"path": "src/spec/unit.spec.ts", "type": "blob"},
            {"path": "package.json", "type": "blob"},
        ]
    )
    assert health.readme == "present"
    assert health.license == "present"
    assert health.ci == "present"
    assert health.tests == "present"
    assert health.dependency_manifest == "present"

    missing = health_from_inventory([])
    assert missing.readme == "missing"
    assert missing.license == "missing"
    assert missing.ci == "missing"
    assert missing.tests == "missing"
    assert missing.dependency_manifest == "missing"


def test_health_contract_handles_malformed_inventory_as_not_found() -> None:
    """A malformed inventory produces Not Found rather than a crash or false missing."""
    health = health_from_inventory(None)
    assert health.readme == "Not Found"
    assert health.license == "Not Found"
