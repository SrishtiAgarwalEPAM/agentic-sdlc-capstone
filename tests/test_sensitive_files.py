"""T-4 sensitive-file inventory tests for FR-12, NFR-1, NFR-2, and AC-9."""

from __future__ import annotations

import pytest

from repodoc.privacy import count_sensitive_files


@pytest.mark.parametrize(
    "filename",
    [
        ".env",
        ".env.production",
        "config.pem",
        "private.key",
        "id_rsa",
        "id_rsa.pub",
        "application_secret.json",
        "credential-store.txt",
        "db-password.backup",
        "access-token.json",
        "private_key.pem",
    ],
)
def test_sensitive_inventory_names_are_counted_without_returning_names(filename: str) -> None:
    """AC-9: sensitive-looking names contribute only to an aggregate count."""
    assert count_sensitive_files([filename]) == 1


def test_sensitive_inventory_matching_is_case_insensitive_and_counts_nested_paths() -> None:
    """AC-9: inventory basenames are matched case-insensitively without path disclosure."""
    assert count_sensitive_files(["src/.ENV.Local", "keys/identity.PEM"]) == 2


def test_ordinary_inventory_names_are_not_counted() -> None:
    """AC-9: ordinary filenames do not contribute to the sensitive-file count."""
    assert count_sensitive_files(["README.md", "src/main.py", "requirements.txt"]) == 0


def test_sensitive_file_count_handles_an_empty_inventory() -> None:
    """AC-9: an empty inventory safely produces a zero count."""
    assert count_sensitive_files([]) == 0


def test_sensitive_patterns_match_secret_and_credential_basename_variants() -> None:
    """AC-9: alternate secret/key credential basename patterns are counted."""
    filenames = [
        "secret",
        "credential.json",
        "password-store",
        "api.token",
        "privatekey",
        "private-key.backup",
    ]

    assert count_sensitive_files(filenames) == len(filenames)
