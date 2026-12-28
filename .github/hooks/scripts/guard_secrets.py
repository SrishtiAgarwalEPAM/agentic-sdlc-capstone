"""PreToolUse: deny tool calls that touch secret files or write credential-looking text."""
import json

from _common import SECRET_FILE, SECRET_TEXT, deny, paths_in, read_event

event = read_event()
tool_input = event.get("tool_input") or event.get("toolInput") or {}
for path in paths_in(tool_input):
    if SECRET_FILE.search(path):
        deny(f"Blocked: '{path}' is a secret file. Secrets must never be read or edited by agents.")
if SECRET_TEXT.search(json.dumps(tool_input)):
    deny("Blocked: tool input contains something that looks like a credential. Use a fake placeholder.")
