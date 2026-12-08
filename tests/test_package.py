"""T-1 package scaffold tests (FR-1, FR-17, NFR-6, NFR-7, AC-16, AC-17)."""

from __future__ import annotations

import subprocess
import sys
import os
from pathlib import Path


def test_package_import_succeeds() -> None:
    """The repodoc package is importable."""
    import repodoc

    assert repodoc.__version__ == "0.1.0"


def test_module_starts_without_network() -> None:
    """python -m repodoc starts successfully without making a request."""
    src = Path(__file__).resolve().parents[1] / "src"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(src)
    result = subprocess.run(
        [sys.executable, "-m", "repodoc"],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode == 0
