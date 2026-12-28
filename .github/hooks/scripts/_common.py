"""Shared helpers for Copilot hook scripts (stdin JSON in, optional JSON out)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SECRET_FILE = re.compile(r"(^|[\\/])(\.env(\.(?!example$|sample$|template$)[\w.-]+)?|[^\\/]*\.(pem|key|p12)|id_rsa[^\\/]*)$")
SECRET_TEXT = re.compile(
    r"AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|sk_live_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
EDIT_WORDS = ("edit", "create", "write", "replace", "patch", "insert")


def read_event() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def tool_name(event: dict) -> str:
    return str(event.get("tool_name") or event.get("toolName") or "")


def is_edit_tool(event: dict) -> bool:
    return any(word in tool_name(event).lower() for word in EDIT_WORDS)


def _as_strings(item) -> list[str]:
    if isinstance(item, str):
        return [item]
    if isinstance(item, list):
        return [entry for entry in item if isinstance(entry, str)]
    return []


def paths_in(value) -> list[str]:
    """Collect string values stored under keys that look like file paths."""
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            if "path" in key.lower() or key.lower() in {"file", "files"}:
                found += _as_strings(item)
            found += paths_in(item)
    elif isinstance(value, list):
        for item in value:
            found += paths_in(item)
    return found


def deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))
    sys.exit(0)
