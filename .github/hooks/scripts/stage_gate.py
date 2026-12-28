"""PreToolUse: no code edits under src/ or tests/ until impl-plan.md is Approved (SDLC gate)."""
import re

from _common import ROOT, deny, is_edit_tool, paths_in, read_event

event = read_event()
if is_edit_tool(event):
    targets = [p for p in paths_in(event.get("tool_input") or event.get("toolInput") or {})
               if re.search(r"(^|[\\/])(src|tests)[\\/]", p)]
    if targets:
        plan = ROOT / "docs" / "sdlc" / "impl-plan.md"
        approved = plan.exists() and re.search(r"^Status:\s*Approved\s*$", plan.read_text(encoding="utf-8"), re.M)
        if not approved:
            deny("Blocked by SDLC gate: docs/sdlc/impl-plan.md is not Approved. "
                 "Complete stages 1-4 and get human approval before implementing.")
