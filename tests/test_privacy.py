"""T-4 README privacy tests for FR-7, AC-5, and AC-6."""

from __future__ import annotations

import pytest

from repodoc.privacy import readme_excerpt


@pytest.mark.parametrize(
    "label",
    [
        "password",
        "passwd",
        "pwd",
        "token",
        "secret",
        "api_key",
        "api-key",
        "apikey",
        "private_key",
        "private-key",
        "privatekey",
    ],
)
@pytest.mark.parametrize("separator", ["=", ":=", ":"])
def test_readme_credential_labels_are_redacted_for_all_separators(
    label: str, separator: str
) -> None:
    """AC-5: recognized credential labels redact values after all separators."""
    credential_value = "fixture-value"

    excerpt = readme_excerpt(f"Intro {label}{separator}{credential_value}")

    assert credential_value not in excerpt
    assert f"{label}{separator}" in excerpt
    assert "[REDACTED]" in excerpt


def test_readme_excerpt_uses_first_nonempty_paragraph_and_normalizes_whitespace() -> None:
    """AC-5: only the first non-empty paragraph is included with normalized whitespace."""
    text = "\n \t\n First\tparagraph\n with   spacing.\n\nSecond paragraph token=fixture-value"

    excerpt = readme_excerpt(text)

    assert excerpt == "First paragraph with spacing."
    assert "Second paragraph" not in excerpt


def test_readme_excerpt_redacts_before_applying_300_character_cap() -> None:
    """AC-5: the excerpt is redacted before truncation at 300 characters."""
    text = ("a" * 290) + " password=fixture-value trailing text"

    excerpt = readme_excerpt(text)

    assert len(excerpt) == 300
    assert "fixture-value" not in excerpt
    assert excerpt.startswith("a" * 290)


def test_readme_excerpt_is_empty_for_empty_or_whitespace_text() -> None:
    """AC-5: empty README text produces an empty excerpt safely."""
    assert readme_excerpt("") == ""
    assert readme_excerpt(" \n\t ") == ""


def test_readme_excerpt_does_not_change_unlabeled_text() -> None:
    """AC-5: token-free README text is preserved after normalizing whitespace."""
    assert readme_excerpt("A normal\n README paragraph.") == "A normal README paragraph."


def test_readme_quoted_credential_value_with_spaces_is_redacted() -> None:
    """AC-5: quoted values are fully redacted even when they contain spaces."""
    excerpt = readme_excerpt('Use password: "fixture value with spaces" in setup.')

    assert "fixture value with spaces" not in excerpt
    assert "[REDACTED]" in excerpt
