"""SessionStart / SubagentStart / SubagentStop / Stop: append one JSON line per event to .sdlc/audit.log."""
import datetime
import json

from _common import ROOT, read_event

event = read_event()
record = {
    "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "event": event.get("hookEventName") or event.get("hook_event_name") or "unknown",
    "agent": event.get("agent_name") or event.get("agentName") or event.get("agent_type") or None,
    "session": str(event.get("sessionId") or event.get("session_id") or "")[:8] or None,
}
log = ROOT / ".sdlc" / "audit.log"
log.parent.mkdir(exist_ok=True)
with log.open("a", encoding="utf-8") as handle:
    handle.write(json.dumps({k: v for k, v in record.items() if v}) + "\n")
