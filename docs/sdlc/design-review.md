# Design Review — EPMCDMETST-77213
Status: Approved

## Findings table

| ID | Severity | Area | Finding | Recommendation | Affected requirement |
|---|---|---|---|---|---|
| DR-7 | Major | Failure modes / empty repositories | The architecture handles empty repositories by skipping an unavailable inventory, but it does not explicitly classify GitHub's empty-repository tree response (commonly HTTP 409) or a missing branch SHA. A 409 encountered for `git/trees/{default_branch_sha}` could fall outside the documented optional-404/text-failure cases and incorrectly prevent the required exit 0 / `Not Found` behavior. | Classify repository metadata as the only fatal lookup boundary; classify empty-size/no-default-branch, inventory 404/409, and unavailable tree payload as inventory unavailable. Mark unavailable health data `Not Found`, continue, and test exit 0. | FR-16, NFR-4, AC-13 |
| DR-8 | Major | Security / README redaction | The credential grammar recognizes `:=` or `:` separators but omits the common `password=`, `token=`, `secret=`, `api_key=`, or `private_key=` forms. Such text could pass recognizable-label detection and expose a matched credential value in the report. | Extend the label grammar to recognize `=`, `:=`, and `:` separators, preserve all existing label forms, redact before paragraph truncation/warning construction, and add positive tests for equals-separated values. | FR-7, NFR-1, NFR-2, AC-5 |
| DR-9 | Major | Testability / health checklist | The fixed health contract says the recursive inventory is the only source of checklist presence, but the README row also says a successful `/readme` result makes README present. If inventory is unavailable or malformed, it still prescribes `Not Found` for the same inventory-dependent contract, so README handling is internally inconsistent. | Choose one source rule: use inventory for presence and mark README `Not Found` whenever inventory is unavailable/malformed, while using `/readme` only for content; or explicitly define and test that README may be present from `/readme`. | FR-8, FR-16, NFR-4, AC-7, AC-13 |
| DR-10 | Minor | Determinism / commit handling | The commit sort is defined for dates, authors, messages, and SHA, but it does not specify placement or tie-breaking when date parsing fails and a commit has `Not Found` for the date. This can leave missing-date ordering implementation-dependent across unchanged source payloads. | Define missing/invalid dates as sorting after valid normalized dates, then apply the existing author/message/SHA tie-breakers, and test mixed valid and missing dates. | FR-11, FR-13, AC-15 |

No open Blockers were found. The request-budget, 404 boundary, health detection, commit ordering, privacy, and quality-gate gaps identified by the prior review have been resolved in the updated architecture, with DR-7 through DR-10 remaining for implementation.

## Agreed design decisions

- **DD-1:** Use a small modular Python 3.11+ CLI package with `argparse`, pinned `requests`, fixed Markdown rendering, and no framework or persistence. **Rationale:** It implements the story with minimal dependency and operational risk.
- **DD-2:** Validate the repository slug and `--max-deps` before any HTTP request. **Rationale:** It is required by FR-2, FR-10, AC-3, and AC-8.
- **DD-3:** Use the fixed maximum budget of five API calls and two content fetches: metadata, recursive inventory, latest release, commits, optional `package.json`, `/readme`, and optional `requirements.txt`. **Rationale:** This closes the previous ambiguity and stays within FR-3/AC-10 under the approved category split.
- **DD-4:** Treat only repository metadata lookup 404/private/inaccessible as fatal exit 2; treat optional 404, invalid text, and missing inventory/data as warning/`Not Found` with exit 0. **Rationale:** It prevents optional failures and empty repositories from being misclassified as inaccessible repositories.
- **DD-5:** Use the fixed health filename rules and five-state contract for each item. **Rationale:** It makes FR-8/AC-7 independently testable and avoids quality scoring.
- **DD-6:** Sort commits deterministically with normalized date descending, author, message, and SHA tie-breakers, bounded to five. **Rationale:** It satisfies FR-11 and FR-13 for ordered and complete recent activity.
- **DD-7:** Do not fetch or disclose sensitive file contents or README credential values, and never output `GITHUB_TOKEN`. **Rationale:** It directly implements FR-4, FR-7, FR-12, NFR-1, and NFR-2.
- **DD-8:** Implement and enforce the 90% coverage command and `pip-audit` workflow for pinned `requests`. **Rationale:** It satisfies NFR-6, NFR-8, AC-16, and AC-17.
- **DD-9:** Resolve DR-7 by explicitly testing empty-repository inventory 409/branch-SHA gaps, DR-8 by broadening credential separators to include `=`, and DR-9 by choosing one README-presence source rule. **Rationale:** These are implementation corrections needed before approval can be unconditional. **No human confirmation is currently required** because these decisions follow the existing requirements.

## Verdict

**Approve with changes**

## Agreed design decisions

- **DD-1:** Use a small modular Python 3.11+ CLI package with `argparse`, `requests`, fixed Markdown rendering, and no framework or persistence. **Rationale:** It matches the requirements and minimizes dependency and operational risk.
- **DD-2:** Validate slug shape and `--max-deps` before HTTP. **Rationale:** This is directly required by FR-2 and AC-3.
- **DD-3:** Map repository lookup 404/private/inaccessible to exit 2; map rate-limit/network failures to exit 3; map successful, empty, and optional-data cases to exit 0. **Rationale:** This preserves the specified fatal and success exit classes.
- **DD-4:** Do not retry rate-limit or network failures. **Rationale:** It directly implements FR-15 and NFR-3.
- **DD-5:** Do not fetch or disclose sensitive file contents and never include `GITHUB_TOKEN` or credential-like README values in output. **Rationale:** This is required by FR-4, FR-7, FR-12, NFR-1, and NFR-2.
- **DD-6:** Use one fixed endpoint and call-budget plan for implementation and tests. **Human confirmation is required** for DR-1; the plan must prove the six-API-plus-two-content limit.
- **DD-7:** Distinguish repository-level 404 from empty/optional endpoint 404. **Rationale:** This closes DR-2 and prevents an empty repository or missing manifest/release from becoming status 2.
- **DD-8:** Add a concrete, testable health-check filename contract and deterministic commit sorting. **Rationale:** These decisions are needed to make AC-7 and AC-15 independently testable.

## Verdict

**Reject**
