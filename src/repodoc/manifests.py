"""Direct runtime dependency parsing for supported manifest formats."""

from __future__ import annotations

import base64
import json
import re
from collections.abc import Mapping
from typing import Any


_PACKAGE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
_REQUIREMENT_PREFIX = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9_.-]*)(?:\[[A-Za-z0-9_,.-]+\])?"
    r"(?:\s*(?:===|==|~=|!=|<=|>=|<|>|@).*)?$"
)


def _validate_maximum(maximum: int) -> int:
    """Validate and normalize a dependency cap."""
    if not isinstance(maximum, int) or isinstance(maximum, bool) or maximum <= 0:
        raise ValueError("Dependency maximum must be a positive integer")
    return maximum


def _sorted_unique(names: Any, maximum: int) -> list[str]:
    """De-duplicate names and apply a deterministic case-insensitive sort."""
    if not isinstance(names, list):
        return []
    unique: dict[str, str] = {}
    for name in names:
        if not isinstance(name, str):
            continue
        normalized = name.strip()
        if not normalized or not _PACKAGE_NAME.fullmatch(normalized):
            continue
        key = normalized.casefold()
        unique.setdefault(key, normalized)
    ordered = sorted(unique.values(), key=lambda name: (name.casefold(), name))
    return ordered[:maximum]


def parse_requirements(text: str | None, maximum: int = 20) -> list[str]:
    """Extract sorted direct package names from requirements.txt text."""
    maximum = _validate_maximum(maximum)
    if not isinstance(text, str):
        return []

    names: list[str] = []
    malformed = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        if " #" in line:
            line = line.split(" #", 1)[0].strip()
        match = _REQUIREMENT_PREFIX.fullmatch(line)
        if not match:
            malformed = True
            continue
        names.append(match.group(1))
    return _sorted_unique(names, maximum)


def _decode_package_payload(payload: Any) -> Any:
    """Decode a JSON object or GitHub REST content payload."""
    if isinstance(payload, Mapping):
        content = payload.get("content")
        if isinstance(content, str):
            encoding = payload.get("encoding")
            if encoding == "base64":
                try:
                    return json.loads(
                        base64.b64decode(content).decode("utf-8")
                    )
                except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
                    return None
        return payload
    if isinstance(payload, str):
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            return None
    return None


def parse_package_json(payload: Any, maximum: int = 20) -> list[str]:
    """Extract sorted runtime dependencies, excluding devDependencies."""
    maximum = _validate_maximum(maximum)
    decoded = _decode_package_payload(payload)
    if not isinstance(decoded, Mapping):
        return []
    dependencies = decoded.get("dependencies")
    if not isinstance(dependencies, Mapping):
        return []
    names = [
        name
        for name in dependencies.keys()
        if isinstance(name, str)
    ]
    return _sorted_unique(names, maximum)


def parse_dependencies(
    requirements_text: str | None,
    package_json: Any,
    maximum: int = 20,
) -> tuple[list[str], list[str]]:
    """Parse both manifests and return de-duplicated dependencies and warnings."""
    maximum = _validate_maximum(maximum)

    requirements_names = parse_requirements(requirements_text, maximum)
    package_names = parse_package_json(package_json, maximum)
    warnings: list[str] = []

    if requirements_text is None:
        warnings.append("requirements.txt: Not Found")
    elif not isinstance(requirements_text, str):
        warnings.append("requirements.txt is malformed")
    elif requirements_text.strip():
        if any(
            line.strip()
            and not line.strip().startswith(("#", "-"))
            and not _REQUIREMENT_PREFIX.fullmatch(line.strip().split(" #", 1)[0].strip())
            for line in requirements_text.splitlines()
        ):
            warnings.append("requirements.txt is malformed")

    if package_json is None:
        warnings.append("package.json: Not Found")
    else:
        decoded = _decode_package_payload(package_json)
        if not isinstance(decoded, Mapping):
            warnings.append("package.json is malformed")

    names = _sorted_unique(requirements_names + package_names, maximum)
    return names, warnings


def parse_package_dependencies(payload: Any, maximum: int = 20) -> list[str]:
    """Compatibility name for package.json dependency parsing."""
    return parse_package_json(payload, maximum)


def parse_manifest_dependencies(
    requirements_text: str | None,
    package_json: Any,
    maximum: int = 20,
) -> tuple[list[str], list[str]]:
    """Compatibility name for combined manifest parsing."""
    return parse_dependencies(requirements_text, package_json, maximum)
