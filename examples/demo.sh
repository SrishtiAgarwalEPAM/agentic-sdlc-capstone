#!/bin/sh
# Offline, deterministic check of the approved Markdown report format.

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd) || exit 2
SAMPLE="$ROOT/examples/sample_output_DOCUMENTATION.md"

for tool in python cmp diff; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "Demo error: required command '$tool' is unavailable." >&2
        exit 2
    fi
done

if [ ! -f "$SAMPLE" ]; then
    echo "Demo error: sample report is missing." >&2
    exit 2
fi

TEMP_REPORT="${TMPDIR:-/tmp}/repodoc-demo-$$.md"
if [ -e "$TEMP_REPORT" ]; then
    echo "Demo error: temporary report path already exists." >&2
    exit 2
fi
trap 'rm -f "$TEMP_REPORT"' 0 HUP INT TERM

(
    cd "$ROOT" || exit 1
    python - "$TEMP_REPORT" <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))

from repodoc.models import HealthInventory, Snapshot
from repodoc.render import render_markdown

snapshot = Snapshot(
    metadata={
        "full_name": "example/demo",
        "description": "A deterministic report-format example.",
        "html_url": "https://example.invalid/example/demo",
    },
    health=HealthInventory(
        readme="present",
        license="Not Found",
        ci="Not Found",
        tests="Not Found",
        dependency_manifest="present",
    ),
    readme="This sample demonstrates the fixed repository snapshot format.",
    warnings=["Release data is unavailable."],
)
Path(sys.argv[1]).write_text(
    render_markdown(snapshot, ["requests==2.33.0"]),
    encoding="utf-8",
)
PY
)
GENERATION_STATUS=$?
if [ "$GENERATION_STATUS" -ne 0 ]; then
    echo "Demo error: deterministic sample generation failed." >&2
    exit 2
fi

if cmp -s "$TEMP_REPORT" "$SAMPLE"; then
    echo "Demo passed: generated report matches the checked-in sample."
    exit 0
fi

echo "Demo drift: generated report differs from the checked-in sample." >&2
diff -u "$SAMPLE" "$TEMP_REPORT" >&2 || :
exit 1
