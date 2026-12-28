# Project-wide instructions (always loaded)

This repo is **docsync**, a Python 3.11+ CLI that generates `DOCUMENTATION.md` from a repository.
It is built through an **agentic SDLC pipeline** (see `docs/PIPELINE.md`). Follow these rules in every chat, agent and prompt.

## Non-negotiables
1. **Source of truth is the artifact chain** in `docs/sdlc/`: requirements.md -> architecture.md -> design-review.md -> impl-plan.md -> code-review.md -> verification-report.md -> pr-description.md. Read the upstream artifact before acting; never contradict an approved one. If it is wrong, raise it, do not silently diverge.
2. **Human in the loop.** Every artifact carries a `Status:` line (`Draft` | `Approved`). Only the human (via the SDLC Orchestrator) approves. Never set `Approved` yourself.
3. **Never emit secrets.** No credentials, tokens, `.env` values or private keys in code, docs, tests, logs or chat. Use obviously fake values in tests.
4. **Missing data is written as the literal text `Not Found`** (`docsync.NOT_FOUND`). Never invent or guess content.
5. **Standard library only** at runtime (zero third-party dependencies). `pytest` is the only dev dependency.

## Conventions
- Requirements have IDs (`FR-n`, `NFR-n`) and acceptance criteria (`AC-n`). Tests, design notes and PR text must reference these IDs.
- Commits use Conventional Commits and include the Jira key: `feat(scanner): skip secret files (PROJ-142)`.
- Keep functions small, named for what they do; prefer clear code to comments.
- Run tests with `python -m pytest`.
