"""T-10 quality-gate tests (AC-16, AC-17)."""

from pathlib import Path
import re

from repodoc.models import HealthInventory, Snapshot
from repodoc.render import render_markdown


ROOT = Path(__file__).resolve().parents[1]


def test_coverage_gate_requires_at_least_90_percent() -> None:
    """The pytest configuration must enforce the approved coverage threshold."""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert "--cov-fail-under=90" in pyproject
    assert "--cov=repodoc" in pyproject


def test_pinned_dependency_manifests_match_the_approved_additions() -> None:
    """Runtime and test/audit dependencies must match T-10's pinned versions."""
    runtime = (ROOT / "requirements.txt").read_text(encoding="utf-8").strip().splitlines()
    development = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").strip().splitlines()

    assert runtime == ["requests==2.33.0"]
    assert set(development) == {
        "pytest==9.0.3",
        "pytest-cov==6.2.1",
        "pip-audit==2.9.0",
    }


def test_documentation_sample_matches_deterministic_report_format() -> None:
    """AC-4/AC-13/AC-15: sample has the fixed format, Not Found values, no secrets."""
    snapshot = Snapshot(
        metadata={
            "full_name": "example/demo",
            "description": "A deterministic report-format example.",
            "html_url": "https://example.invalid/example/demo",
        },
        health=HealthInventory(
            readme="present",
            license="Not Found",
            ci="Not Found",
            tests="Not Found",
            dependency_manifest="present",
        ),
        readme="This sample demonstrates the fixed repository snapshot format.",
        warnings=["Release data is unavailable."],
    )
    expected = render_markdown(snapshot, ["requests==2.33.0"])
    sample_path = ROOT / "examples" / "sample_output_DOCUMENTATION.md"
    sample = sample_path.read_text(encoding="utf-8")

    assert sample == expected
    assert "Not Found" in sample
    assert not re.search(r"REALSECRET|realpass|ghp_|AKIA|BEGIN .*PRIVATE", sample, re.I)


def test_impl_plan_records_t9_complete_and_t10_complete() -> None:
    """The implementation plan must integrate final task status and audit result."""
    plan = (ROOT / "docs" / "sdlc" / "impl-plan.md").read_text(encoding="utf-8")

    assert "- T-9: Complete" in plan
    assert "- T-10: Complete — pinned requests 2.33.0 audit passed" in plan
