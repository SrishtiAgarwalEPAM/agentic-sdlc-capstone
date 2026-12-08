"""Safe local Markdown file writing."""

from __future__ import annotations

from pathlib import Path


def write_markdown(output: str | Path, markdown: str) -> bool:
    """Overwrite a UTF-8 Markdown file and report local I/O failure safely."""
    if not isinstance(markdown, str):
        return False
    try:
        path = Path(output)
        if "\x00" in str(path):
            return False
        path.write_text(markdown, encoding="utf-8", newline="")
        return True
    except (OSError, TypeError, ValueError):
        return False


def write_report(output: str | Path, markdown: str) -> bool:
    """Compatibility alias for Markdown file writing."""
    return write_markdown(output, markdown)
