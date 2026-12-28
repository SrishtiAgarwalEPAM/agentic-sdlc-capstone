# Pipeline guide

## Architecture
```mermaid
flowchart TD
  U([Human]) -->|Jira key| O[SDLC Orchestrator]
  O -->|subagent| A1[1 Requirements Analyst]-->|requirements.md| G1{{Human gate}}
  G1 --> A2[2 Architect]-->|architecture.md| G2{{Human gate}}
  G2 --> A3[3 Design Reviewer]-->|design-review.md| G3{{Human gate}}
  A3 -. Blocker .-> A2
  G3 --> A4[4 Planner]-->|impl-plan.md| G4{{Human gate}}
  G4 --> A5[5 Implementer]-->|src/ tests/| A6[6 Code Reviewer]-->|code-review.md| G6{{gate}}
  A6 -. Blocker .-> A5
  G6 --> A7[7 Verifier]-->|verification-report.md| A8[8 PR Author]-->PR([Pull Request])
  A7 -. FAIL .-> A5
  H[[Hooks: guard_secrets, stage_gate, audit_log]] -.-> O
```
Design principles: (1) **artifacts are the interface** between agents - each reads files, writes one file; (2) **orchestrator owns control flow**, specialists own content; (3) **humans approve**, agents never self-approve; (4) **hooks enforce** what instructions only request.

## Assignment step -> Copilot feature
| Step | Agent | Prompt | Skill / Instruction | Hook / tool |
|------|-------|--------|---------------------|-------------|
| 1 Requirements | Requirements Analyst | `/sdlc-1-requirements` | skill `jira-story-intake`; artifacts instructions | Atlassian MCP |
| 2 Architecture | Architect | `/sdlc-2-architecture` | artifacts instructions | - |
| 3 Design Review | Design Reviewer | `/sdlc-3-design-review` | security instructions | - |
| 4 Plan | Implementation Planner | `/sdlc-4-plan` | - | - |
| 5 Implement | Implementer | `/sdlc-5-implement` | python + security instructions, `copilot-instructions.md` | **stage_gate**, **guard_secrets**, terminal (pytest) |
| 6 Review | Code Reviewer | `/sdlc-6-review` | skill `code-review-checklist` | read-only execute |
| 7 Verify | Verifier | `/sdlc-7-verify` | - | terminal (pytest, pip-audit, demo) |
| 8 PR | PR Author | `/sdlc-8-pr` | skill `pr-authoring` | GitHub tool / `gh` |
| All | **SDLC Orchestrator** | `/sdlc-run` | - | **audit_log** |

## Customization features used
- **Custom instructions** - repo-wide rules; `applyTo` file-scoped rules.
- **Custom agents** - role, least-privilege `tools`, `handoffs` (guided manual flow), `agents:` allow-list (orchestrator's subagents).
- **Prompt files** - one-click stage entry points with `${input:...}` variables.
- **Skills** - on-demand playbooks (templates, checklists).
- **Hooks** - deterministic guardrails at lifecycle points (`PreToolUse`, `SubagentStart/Stop`, `Stop`).
- **MCP** - Jira/Confluence access.

## Two ways to run a stage
*Automated:* Orchestrator calls the specialist as a **subagent** (isolated context, returns a summary). Subagents cannot ask you questions, so any `Clarifying Questions` come back through the orchestrator.
*Manual:* run the stage prompt directly, or use a **handoff** button on the previous agent. Useful for stage 1 (conversational) and for demos.

## Hooks
| Script | Event | Behaviour |
|--------|-------|-----------|
| `guard_secrets.py` | PreToolUse | Denies tool calls that touch `.env`/keys or carry credential-like text |
| `stage_gate.py` | PreToolUse | Denies edits under `src/` / `tests/` until `impl-plan.md` has `Status: Approved` |
| `audit_log.py` | Session/Subagent/Stop | Appends JSON lines to `.sdlc/audit.log` |

## Verify on your VS Code before demoing (these features evolve)
1. **Agent file keys** (`agents:`, `handoffs`, `tools`) - open Chat -> Configure Chat -> Agents; fix any key VS Code flags.
2. **Tool names** - `atlassian/*` and `github/*` must match your MCP server names (see `.vscode/mcp.json`); adjust in each agent's `tools:`. If your Jira connector has a different server name, rename it.
3. **Hooks** - the format in `.github/hooks/sdlc-hooks.json` follows VS Code's hook documentation at time of writing (preview feature; may need enabling by setting/org policy). The scripts are tested with piped JSON (`tests/test_hooks.py`), but check that your build passes `tool_name`/`tool_input` as assumed: after one agent run, `.sdlc/audit.log` should show real events. If edits aren't being blocked, print the stdin payload from a hook once and adjust `_common.py`.
4. **Subagents** - require a Copilot build that supports `#runSubagent`/the `agent` tool. If unavailable, use the handoff buttons and stage prompts instead.
5. **Skills** - need skills support enabled; if not, move content into instructions.

## Adapting to your own story
Replace nothing in `.github/` except the Python-specific bits (`python.instructions.md`, checklist commands). Run `/sdlc-run YOUR-KEY`. Delete `docs/sdlc/*` first (or keep as reference in another folder) so the orchestrator does not resume from the sample run-log.
