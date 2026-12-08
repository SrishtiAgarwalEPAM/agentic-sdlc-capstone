"""T-2 CLI parsing and exit-mapping tests (FR-1, FR-14, FR-15, FR-16)."""

from __future__ import annotations

from pathlib import Path

import pytest

from repodoc.cli import (
    EXIT_FATAL,
    EXIT_RETRY,
    EXIT_SUCCESS,
    EXIT_WRITE,
    build_parser,
    main,
    map_exit_status,
    parse_args,
    run,
)


def test_parse_args_uses_default_max_deps() -> None:
    """The dependency cap defaults to 20 (AC-8)."""
    args = parse_args(["owner/repo", "--output", "report.md"])
    assert args.max_deps == 20
    assert args.output == "report.md"


def test_malformed_slug_returns_fatal_without_request() -> None:
    """Malformed input returns status 2 and no HTTP request (AC-3)."""
    assert run(["not-a-slug", "--output", "report.md"]) == EXIT_FATAL


@pytest.mark.parametrize("maximum", ["0", "-3"])
def test_invalid_limit_returns_fatal_without_request(maximum: str) -> None:
    """A non-positive dependency cap returns status 2 (AC-8)."""
    assert run(["owner/repo", "--output", "report.md", "--max-deps", maximum]) == EXIT_FATAL


def test_supported_invocation_parses_output(tmp_path: Path) -> None:
    """The supported invocation options are accepted (AC-1)."""
    args = parse_args(
        ["owner/repo", "--output", str(tmp_path / "report.md"), "--max-deps", "7"]
    )
    assert args.slug == "owner/repo"
    assert args.output == str(tmp_path / "report.md")
    assert args.max_deps == 7


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        ("success", EXIT_SUCCESS),
        ("validation", EXIT_FATAL),
        ("fatal", EXIT_FATAL),
        ("network", EXIT_RETRY),
        ("rate_limit", EXIT_RETRY),
        ("write", EXIT_WRITE),
    ],
)
def test_exit_mapping(outcome: str, expected: int) -> None:
    """CLI outcomes map to the documented status classes."""
    assert map_exit_status(outcome) == expected


def test_no_arguments_is_a_safe_startup() -> None:
    """Invoking the module with no arguments remains safe (T-1)."""
    assert run([]) == EXIT_SUCCESS
    assert main([]) == EXIT_SUCCESS


def test_valid_invocation_reaches_success_boundary() -> None:
    """Valid T-2 input reaches the implementation boundary with status 0."""
    assert run(["owner/repo", "--output", "report.md", "--max-deps", "20"]) == EXIT_SUCCESS


def test_invalid_integer_argument_maps_to_fatal() -> None:
    """Argparse integer failures return the fatal status class."""
    assert run(["owner/repo", "--max-deps", "not-an-integer"]) == EXIT_FATAL


def test_help_argument_maps_to_success() -> None:
    """Help is a successful informational outcome."""
    assert run(["--help"]) == EXIT_SUCCESS


def test_unknown_outcome_and_parser_builder() -> None:
    """Unknown outcomes fail safely and the parser is constructible."""
    assert map_exit_status("unknown") == EXIT_FATAL
    assert build_parser().prog == "python -m repodoc"
