# EPMCDMETST-77213: Repository documentation snapshot CLI

Status: Approved

## Summary

Adds `repodoc`, a Python CLI that generates a deterministic Markdown documentation-health snapshot for a GitHub repository without cloning or modifying it. The implementation validates input, bounds GitHub REST activity, protects credentials and sensitive files, renders a fixed report, and maps failures to the required exit statuses.

This PR implements [EPMCDMETST-77213](https://jira.epam.com/browse/EPMCDMETST-77213) and carries the approved SDLC artifact chain: [requirements](requirements.md) → [architecture](architecture.md) → [design review](design-review.md) → [implementation plan](impl-plan.md) → [code review](code-review.md) → [verification report](verification-report.md).

## Changes Made

- `CHANGELOG.md` — Added the Keep a Changelog `Unreleased` entry for the CLI, security protections, and verification/demo additions.
- `README.md` — Added repository documentation for the project.
- `pyproject.toml` — Added the `repodoc` package configuration and pytest coverage gate.
- `requirements.txt` — Pinned the story-approved runtime dependency `requests==2.33.0`.
- `requirements-dev.txt` — Pinned pytest, pytest-cov, and pip-audit tooling.
- `requirements.md` — Added the upstream requirements summary retained at the repository root.
- `architecture.md` — Added the repository-level architecture summary.
- `design-review.md` — Added the repository-level design-review summary.
- `impl-plan.md` — Added the repository-level implementation-plan summary.
- `src/repodoc/__init__.py` — Added the package entry point.
- `src/repodoc/__main__.py` — Added `python -m repodoc` dispatch.
- `src/repodoc/activity.py` — Added release and recent-commit normalization and deterministic ordering.
- `src/repodoc/cli.py` — Added argument validation, orchestration, exit mapping, and output dispatch.
- `src/repodoc/client.py` — Added bounded read-only GitHub REST access and HTTP/network/error classification.
- `src/repodoc/collector.py` — Added snapshot collection, empty-repository handling, health inventory, and optional-failure classification.
- `src/repodoc/errors.py` — Added typed outcome/error handling for API and network cases.
- `src/repodoc/manifests.py` — Added runtime dependency parsing, sorting, deduplication, and dependency limits.
- `src/repodoc/models.py` — Added normalized snapshot and report data models.
- `src/repodoc/privacy.py` — Added README credential redaction and sensitive-file-name counting.
- `src/repodoc/render.py` — Added fixed-order deterministic Markdown rendering.
- `src/repodoc/writer.py` — Added silent file overwrite and local write-error handling.
- `tests/conftest.py` — Added shared test fixtures and setup.
- `tests/test_activity.py`, `tests/test_commits.py`, `tests/test_release.py` — Added activity and commit/release normalization coverage.
- `tests/test_budget.py` — Added API and content request-budget coverage.
- `tests/test_cli.py`, `tests/test_validation.py`, `tests/test_cli_integration.py` — Added CLI parsing, validation, exit, and orchestration coverage.
- `tests/test_client.py` — Added REST response, 404/private, retry, and network-failure coverage.
- `tests/test_collector.py`, `tests/test_empty_repository.py`, `tests/test_health.py` — Added collection, empty-repository, and health coverage.
- `tests/test_end_to_end.py` — Added complete mocked report-generation coverage.
- `tests/test_manifests.py` — Added requirements/package dependency parsing coverage.
- `tests/test_package.py` — Added package/import and quality configuration coverage.
- `tests/test_privacy.py`, `tests/test_sensitive_files.py` — Added credential redaction and sensitive-file privacy coverage.
- `tests/test_quality.py` — Added coverage-gate and pinned-dependency audit assertions.
- `tests/test_render.py`, `tests/test_writer.py` — Added deterministic Markdown and output overwrite coverage.
- `examples/demo.sh` — Added the end-to-end success/drift/error demo.
- `examples/sample_output_DOCUMENTATION.md` — Added the deterministic documentation sample.
- `docs/sdlc/requirements.md` — Recorded the approved requirements and acceptance criteria.
- `docs/sdlc/architecture.md` — Recorded the approved implementation architecture and request budget.
- `docs/sdlc/design-review.md` — Recorded the approved design decisions and closed review findings.
- `docs/sdlc/impl-plan.md` — Recorded the implementation tasks and completion status.
- `docs/sdlc/code-review.md` — Recorded the approved code-review verdict and closed Blocker/minor findings.
- `docs/sdlc/verification-report.md` — Recorded the approved PASS verification evidence.
- `docs/sdlc/run-log.md` — Recorded the Stage 1-8 SDLC status and artifact chain.
- `docs/PIPELINE.md` — Documented pipeline usage and stage flow.
- `docs/sdlc/pr-description.md` — Added this complete PR description.

## Test Evidence

Actual pytest output from `docs/sdlc/verification-report.md`:

```text
Name                       Stmts   Miss  Cover   Missing
src\repodoc\__init__.py        1      0   100%
src\repodoc\__main__.py        3      0   100%
src\repodoc\activity.py      103     16    84%   27, 54, 81-86, 102, 108-109, 112-113, 129-130, 141
src\repodoc\cli.py           125      8    94%   37, 59-60, 102, 110-111, 171-172
src\repodoc\client.py        136     11    92%   98-99, 125, 129-131, 157, 190, 213, 228, 239
src\repodoc\collector.py      91      8    91%   48, 102, 126, 165-166, 175, 188-189
src\repodoc\errors.py         11      0   100%
src\repodoc\manifests.py      94     14    85%   29, 33, 36, 56, 70-77, 95, 119, 142, 151
src\repodoc\models.py         24      0   100%
src\repodoc\privacy.py        25      0   100%
src\repodoc\render.py         98      4    96%   23, 29, 44, 81
src\repodoc\writer.py         15      0   100%
TOTAL                        726     61    92%
Required test coverage of 90% reached. Total coverage: 91.60%
============================= 164 passed in 1.92s =============================
```

Exit code: `0`

Additional recorded verification:

- Demo success: `Demo passed: generated report matches the checked-in sample.`; exit `0`
- Temporary-copy drift: exit `1`
- Sample missing: `Demo error: sample report is missing.`; exit `2`
- Secret scan: `No matches found`
- Determinism: `Determinism passed: two generations equal the checked-in sample.`
- Runtime audit: `No known vulnerabilities found`; exit `0`
- Development audit: `No known vulnerabilities found`; exit `0`

## Known Limitations

- `Not Found` remains the report value for unavailable license, CI, tests, latest release, and recent activity facts in the checked-in documentation sample.
- The report has no generation timestamp.
- Response-time targets are not specified or enforced.
- Exact Markdown labels beyond the required sections and accepted answer behavior remain limited to the implemented deterministic format.
- Sensitive-looking files are counted only; their contents are not fetched or exposed.
- Optional endpoints may produce warnings rather than fatal failures.
- The runtime has the story-approved pinned `requests==2.33.0` exception; no other runtime dependency is included.
- No real-GitHub verification was included in the automated suite; network-dependent tests use mocks.

## Reviewer Checklist

- [x] Jira key and artifact chain are linked.
- [x] Changes are limited to repository snapshot implementation and SDLC artifacts.
- [x] `GITHUB_TOKEN` and credential-like README values are not exposed.
- [x] Sensitive-looking files are not fetched or disclosed.
- [x] Repository 404/private, network/rate-limit, empty, optional-failure, and write failure paths are covered.
- [x] Deterministic ordering and silent overwrite behavior are covered.
- [x] 164 pytest tests passed with 91.60% coverage.
- [x] Runtime and development dependency audits reported no known vulnerabilities.
- [x] Code-review verdict recorded PASS with no open Blockers.
- [x] Verification verdict recorded PASS.
