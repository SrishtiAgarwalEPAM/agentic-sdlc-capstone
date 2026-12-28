---
applyTo: "docs/sdlc/**/*.md"
description: Structure rules for SDLC artifact documents
---
Every artifact starts with this header block, then content:

```
# <Title> — <JIRA-KEY>
Status: Draft | Approved
Produced by: <agent name>
Inputs: <upstream artifact paths>
```
- Keep it scannable: tables for comparisons, short bullets, no filler.
- Trace everything: reference `FR-`/`NFR-`/`AC-` IDs and, from the plan onward, task IDs (`T-n`).
- List **Open Questions** and **Assumptions** explicitly rather than burying them.
