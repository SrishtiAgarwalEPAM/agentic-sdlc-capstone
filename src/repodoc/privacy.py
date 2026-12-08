"""README redaction and sensitive-file name handling (FR-7, FR-12)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable


_CREDENTIAL_LABELS = (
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
)
_CREDENTIAL_ASSIGNMENT = re.compile(
    r"(?P<prefix>(?<!\w)(?:"
    + "|".join(re.escape(label) for label in sorted(_CREDENTIAL_LABELS, key=len, reverse=True))
    + r")\s*(?::=|=|:)[ \t]*)"
    + r"(?P<value>'[^'\r\n]*'|\"[^\"\r\n]*\"|[^\s]+)",
    re.IGNORECASE,
)
_SENSITIVE_CREDENTIAL_BASENAME = re.compile(
    r"^(?:.*[_.-])?(?:secret|credential|password|token|private[_.-]?key)(?:[_.-].*)?$"
)


def readme_excerpt(readme: str) -> str:
    """Return a safe first-paragraph excerpt, capped at 300 characters."""
    paragraph: list[str] = []
    for line in readme.splitlines():
        if not line.strip():
            if paragraph:
                break
            continue
        paragraph.append(line)

    normalized = re.sub(r"\s+", " ", " ".join(paragraph)).strip()
    redacted = _CREDENTIAL_ASSIGNMENT.sub(r"\g<prefix>[REDACTED]", normalized)
    return redacted[:300]


def count_sensitive_files(file_names: Iterable[str | Path]) -> int:
    """Count sensitive-looking inventory basenames without returning their names."""
    count = 0
    for file_name in file_names:
        basename = str(file_name).replace("\\", "/").rsplit("/", 1)[-1].lower()
        if (
            basename == ".env"
            or basename.startswith(".env.")
            or basename == "id_rsa"
            or basename.startswith("id_rsa.")
            or basename.endswith(".pem")
            or basename.endswith(".key")
            or _SENSITIVE_CREDENTIAL_BASENAME.fullmatch(basename) is not None
        ):
            count += 1
    return count
