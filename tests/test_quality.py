"""T-10 quality-gate tests (AC-16, AC-17)."""

from pathlib import Path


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
        "pytest==8.4.1",
        "pytest-cov==6.2.1",
        "pip-audit==2.9.0",
    }


def test_impl_plan_records_t9_complete_and_t10_complete() -> None:
    """The implementation plan must integrate final task status and audit result."""
    plan = (ROOT / "docs" / "sdlc" / "impl-plan.md").read_text(encoding="utf-8")

    assert "- T-9: Complete" in plan
    assert "- T-10: Complete — pinned requests 2.33.0 audit passed" in plan
