# Implementation Plan — EPMCDMETST-77213
Status: Approved
Produced by: Implementation Planner
Inputs: `docs/sdlc/requirements.md`, `docs/sdlc/architecture.md`, `docs/sdlc/design-review.md`

## Task batches

Dependencies below are strict: each task appears only after every task in **Depends on**.

| ID | Title | Description | Files touched | Requirement IDs | Depends on | Priority | Size | Tests to write first |
|---|---|---|---|---|---|---|---|---|
| T-1 | Create package, manifest, and test configuration | Add the minimal `repodoc` package layout, module entry point, pinned runtime manifest, pinned test/audit tooling configuration, and pytest coverage threshold. Do not implement behavior yet beyond importable placeholders. | `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `src/repodoc/__init__.py`, `src/repodoc/__main__.py`, `tests/conftest.py` | FR-1, FR-17, NFR-6, NFR-7, NFR-8, AC-16, AC-17 | — | P0 | S | Test package import and `python -m repodoc` startup without network. |
| T-2 | Add CLI validation and exit mapping | Implement `argparse` parsing for `OWNER/NAME`, `--output`, and `--max-deps` (default 20), validate slug and positive limit before HTTP, and map validation, fatal, optional, and write outcomes to the specified exits. | `src/repodoc/cli.py`, `src/repodoc/__main__.py`, `tests/test_cli.py`, `tests/test_validation.py` | FR-1, FR-2, FR-10, FR-14, FR-15, FR-16, NFR-1, AC-1, AC-3, AC-8, AC-11, AC-12, AC-13 | T-1 | P0 | M | Malformed slug/no HTTP; zero/negative max/no HTTP; default 20; overwrite; exit mappings. |
| T-3 | Implement bounded GitHub REST client | Implement read-only `requests` calls, optional bearer token, bounded timeouts, category accounting, no retries, HTTP/JSON classification, and repository 404 versus optional 404 handling. Never serialize credentials. | `src/repodoc/client.py`, `src/repodoc/errors.py`, `tests/test_client.py`, `tests/test_budget.py` | FR-3, FR-4, FR-14, FR-15, NFR-1, NFR-3, AC-6, AC-10, AC-11, AC-12 | T-1, T-2 | P0 | L | Repository 404/private/rate-limit/network; no retry; five-API/two-content limits; optional 404. |
| T-4 | Implement README privacy and sensitive-file detection | Normalize README paragraphs, redact recognized credential labels with `=`, `:=`, or `:` separators before the 300-character cap, and count only sensitive-looking inventory names without fetching or exposing them. | `src/repodoc/privacy.py`, `tests/test_privacy.py`, `tests/test_sensitive_files.py` | FR-7, FR-12, NFR-1, NFR-2, AC-5, AC-6, AC-9 | T-1 | P0 | M | Equals/colon labels; first paragraph; whitespace; 300 cap; token-free text; `.env`/`.pem`/`.key`/`id_rsa` count only. |
| T-5 | Implement snapshot collection and health inventory | Coordinate metadata, recursive inventory, release, commits, README, and manifests; classify 404/409/missing branch/malformed inventory as empty or optional `Not Found`; use inventory only for README health presence, while `/readme` supplies text only. | `src/repodoc/collector.py`, `src/repodoc/models.py`, `tests/test_collector.py`, `tests/test_empty_repository.py`, `tests/test_health.py` | FR-5, FR-6, FR-8, FR-9, FR-11, FR-16, NFR-4, AC-4, AC-7, AC-13, AC-14 | T-2, T-3, T-4 | P0 | L | Empty size/409/branch-SHA; inventory 404/malformed; README present/missing/`Not Found`; optional endpoint failures. |
| T-6 | Implement direct dependency parsing | Parse `requirements.txt` and `package.json` runtime dependencies, exclude development dependencies, de-duplicate/sort, enforce the cap, and substitute warnings/`Not Found` for malformed or missing manifests. | `src/repodoc/manifests.py`, `tests/test_manifests.py` | FR-10, NFR-4, AC-8, AC-14 | T-1, T-3 | P0 | M | Requirements/runtime package dependencies; development exclusion; sorting/cap; default 20; malformed manifests. |
| T-7 | Implement deterministic release and commit normalization | Normalize optional release data and commits; sort commits by normalized UTC date descending, invalid/missing dates after valid dates, then author, message, and SHA; return at most five entries and one warning for unavailable payload fields. | `src/repodoc/activity.py`, `tests/test_activity.py`, `tests/test_commits.py`, `tests/test_release.py` | FR-9, FR-11, FR-13, NFR-4, AC-4, AC-14, AC-15 | T-3, T-5 | P1 | M | Present/missing release; five/fewer commits; mixed valid/missing dates; author/message/SHA tie-breakers. |
| T-8 | Implement deterministic Markdown rendering and file writing | Render overview, README, health checklist, latest release, capped dependencies, recent activity, and warnings in fixed order; omit timestamps; write caller-selected output silently and safely handle write failures. | `src/repodoc/render.py`, `src/repodoc/writer.py`, `src/repodoc/cli.py`, `tests/test_render.py`, `tests/test_writer.py` | FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-13, AC-1, AC-2, AC-4, AC-15 | T-4, T-5, T-6, T-7 | P0 | L | Fixed section order; no timestamp; overwrite; bytes-identical rerun; local write failure. |
| T-9 | Complete CLI orchestration and API budget integration | Connect validation, metadata, collection, rendering, and writer; expose token-safe success/failure text; assert end-to-end request ordering and no retry or excess request. | `src/repodoc/cli.py`, `src/repodoc/__main__.py`, `tests/test_cli_integration.py`, `tests/test_end_to_end.py` | FR-1, FR-3, FR-4, FR-5, FR-14, FR-15, FR-16, NFR-1, NFR-3, AC-1, AC-6, AC-10, AC-11, AC-12, AC-13, AC-14 | T-2, T-3, T-4, T-5, T-6, T-7, T-8 | P0 | L | Mocked full report success; both manifests; neither manifest; empty; 404/private; rate/network; token absence. |
| T-10 | Add quality gates and dependency audit | Configure/execute the 90% coverage gate and `pip-audit`; document only the approved pinned dependency additions and leave the repository standard-library-only instruction unchanged. | `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `tests/test_quality.py`, `docs/sdlc/impl-plan.md` | FR-17, NFR-6, NFR-8, AC-16, AC-17 | T-1, T-9 | P1 | S | Coverage command exceeds 90%; pinned manifest and audit workflow pass; no secret fixtures. |

## Blocked tasks

| Task | Waits on | Why blocked |
|---|---|---|
| T-2 | T-1 | CLI modules and test configuration must exist before validation behavior can be implemented and tested. |
| T-3 | T-1, T-2 | The HTTP client depends on package/config scaffolding and the CLI boundary that guarantees malformed input never reaches network code. |
| T-4 | T-1 | Privacy behavior is independently implementable after the package exists, but does not depend on HTTP or CLI orchestration. |
| T-5 | T-2, T-3, T-4 | Collection requires validated input, the bounded client, and safe README/sensitive-file handling. |
| T-6 | T-1, T-3 | Manifest parsing needs package scaffolding and client payload delivery. |
| T-7 | T-3, T-5 | Release and commit normalization needs bounded payloads and normalized snapshot collection. |
| T-8 | T-4, T-5, T-6, T-7 | Rendering needs every normalized report component before fixed Markdown can be assembled. |
| T-9 | T-2, T-3, T-4, T-5, T-6, T-7, T-8 | End-to-end orchestration can only be completed after all report components and exit behavior exist. |
| T-10 | T-1, T-9 | Coverage and audit gates require the complete suite and final manifest configuration. |

## Definition of done for every task

- Tests named in the task are written before implementation and pass with mocked network I/O.
- `python -m pytest --cov=repodoc --cov-report=term-missing --cov-fail-under=90` passes for the final suite, and T-10 confirms the gate.
- The implementation adds no real-looking credentials or secret fixtures; `GITHUB_TOKEN` and matched README values never appear in report, warnings, or process output.
- Every touched behavior is traceable to the listed FR/NFR/AC IDs and to task dependencies.
- No real GitHub request is made by automated tests.
- No source or test change is made outside the files listed for the task unless a later task explicitly updates it.

## Dependencies and package changes

| Name | Pinned version | Type | Reason | Manifest change |
|---|---|---|---|---|
| `requests` | `==2.33.0` | Runtime | Story-mandated GitHub REST HTTP client, updated to the human-approved audited version under FR-17/NFR-8. | Add to `requirements.txt`. |
| `pytest` | `==8.4.1` | Test | Run the automated suite; no real network via mocks. | Add to `requirements-dev.txt`. |
| `pytest-cov` | `==6.2.1` | Test | Enforce the 90% coverage gate. | Add to `requirements-dev.txt`. |
| `pip-audit` | `==2.9.0` | Audit | Audit the pinned runtime dependency for FR-17/NFR-8. | Add to `requirements-dev.txt`. |

No framework, persistence, cloning, or transitive dependency-resolution package is planned. The repository’s standard-library-only runtime instruction is left unchanged except for the permitted story-specific `requests` addition.

## Risks

- **Empty/invalid inventory ambiguity:** Treat inventory 404/409, missing default branch, malformed tree payload, and empty repositories as `Not Found`, not fatal. Mitigation: T-5 fixture coverage.
- **README health inconsistency:** Inventory is the sole README health-presence source; `/readme` is content-only. Mitigation: T-5 tests.
- **Secret leakage:** Broad redaction is difficult to test exhaustively. Mitigation: T-4 redacts `=`, `:=`, and `:` forms before truncation and uses token-safe fixtures.
- **Request-budget drift:** Optional endpoints can exceed approved counts if collection is not centralized. Mitigation: T-3/T-9 call accounting and exact endpoint tests.
- **Determinism:** Commit/date and dependency ordering can vary by payload shape. Mitigation: T-6/T-7 normalized sorting and byte-for-byte rerun test.
- **Audit reproducibility:** Dependency drift could invalidate audit findings. Mitigation: pinned runtime and tooling versions plus T-10 audit.

## Suggested commit plan

1. `T-1: scaffold repodoc package and test configuration`
2. `T-2: add CLI validation and exit mapping`
3. `T-3: implement bounded GitHub client`
4. `T-4: add README redaction and sensitive-file detection`
5. `T-5: add snapshot and health collection`
6. `T-6: add direct dependency parsing`
7. `T-7: add deterministic release and commit handling`
8. `T-8: add Markdown rendering and file output`
9. `T-9: complete and test CLI orchestration`
10. `T-10: enable and verify coverage and dependency audit`

## Verification

Topological order is enforced by the **Depends on** column: T-1 → T-2/T-4/T-6; T-3 follows T-2; T-5 follows T-2/T-3/T-4; T-7 follows T-3/T-5; T-8 follows T-4/T-5/T-6/T-7; T-9 follows T-8 and all direct prerequisites; T-10 follows T-9. This graph contains no dependency cycle.

## Task status

- T-1: Complete
- T-2: Complete
- T-3: Complete
- T-4: Complete
- T-5: Complete
- T-6: Complete
- T-7: Complete
- T-8: Complete
- T-9: Complete
- T-10: Complete — pinned requests 2.33.0 audit passed

## Open questions

- None for implementation; the approved architecture supplies the fixed endpoint/budget plan and the design review supplies the remaining implementation decisions.

## Assumptions

- The approved upstream context controls even where the source architecture file is labeled Draft.
- The README health check uses recursive inventory as the sole presence source; `/readme` provides text only.
- The implementation will add a `requirements.txt` for runtime dependencies and a `requirements-dev.txt` for test/audit tooling.
- Invalid local output paths remain a safe non-success outcome, while repository outcomes use statuses 0, 2, and 3 exactly as specified.
