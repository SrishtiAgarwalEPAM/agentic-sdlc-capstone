---
applyTo: "src/**/*.py,tests/**/*.py"
description: Python coding standards for docsync
---
- Python 3.11+, type hints on public functions, `pathlib.Path` not `os.path`.
- No third-party runtime imports. No `print` outside `cli.py`.
- Never catch bare `Exception`; catch the narrowest error and convert to a user-safe message.
- Anything written to output passes through `docsync.redact.redact()`.
- Tests: one behaviour per test, name states the behaviour, cover happy path AND `Not Found` / empty / failure paths, mock all network I/O (no real HTTP in tests), no real-looking secrets.
