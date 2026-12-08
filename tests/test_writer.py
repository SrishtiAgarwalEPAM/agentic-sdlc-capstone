"""T-8 file-writing tests (FR-5, AC-1, AC-2)."""

from __future__ import annotations

from pathlib import Path

from repodoc.writer import write_markdown, write_report


def test_write_overwrites_bytes_identically(tmp_path: Path) -> None:
    """AC-2/AC-15: the selected file is overwritten and reruns are byte-identical."""
    output = tmp_path / "snapshot.md"
    output.write_text("old", encoding="utf-8")

    assert write_markdown(output, "# Snapshot\n") is True
    first = output.read_bytes()
    assert write_report(output, "# Snapshot\n") is True
    assert output.read_bytes() == first == b"# Snapshot\n"


def test_local_write_failure_is_safe(tmp_path: Path) -> None:
    """A directory or unwritable path produces a non-success boolean, not an exception."""
    assert write_markdown(tmp_path, "content") is False


def test_invalid_markdown_or_output_is_rejected() -> None:
    """Non-string content and null-byte paths are safe write failures."""
    assert write_markdown("bad\x00path", "content") is False
    assert write_report("unused.md", None) is False
