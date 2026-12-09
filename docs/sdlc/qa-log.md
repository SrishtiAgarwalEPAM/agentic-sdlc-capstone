# Q&A Log — EPMCDMETST-77213

| Round | Question | Proposed default | Human answer |
|---|---|---|---|
| 1 | Is access limited to an authenticated customer retrieving their own policy? | Not Found | No. Prior answer from the earlier story version: unauthenticated, policy-ID-only access with no ownership check. Superseded for this practice exercise by Round 2. |
| 1 | What is the exact HTTP endpoint contract? | Not Found | Not Found in the earlier story version. Superseded for this practice exercise by Round 2. |
| 1 | What policy ID syntax applies? | Not Found | Not Found in the earlier story version. Superseded for this practice exercise by Round 2. |
| 1 | What types and formats apply to response fields? | Not Found | Not Found in the earlier story version. Superseded for this practice exercise by Round 2. |
| 1 | What authoritative system supplies policy data? | Not Found | Not Found in the earlier story version. Superseded for this practice exercise by Round 2. |
| 1 | What performance, availability, reliability, and capacity targets apply? | Not Found | Not Found in the earlier story version. Superseded where specified for this practice exercise by Round 2; other targets remain Not Found. |
| 1 | What error response bodies apply? | Not Found | Not Found in the earlier story version. Error-body schemas remain Not Found under Round 2. |
| 2 | What endpoint, request parameter, and media type apply? | Not Found until supplied by the human | For this practice exercise only: `GET /api/v1/policies`, mandatory `policyId` query parameter, `application/json`. |
| 2 | What policy ID syntax and status behavior apply? | Not Found until supplied by the human | Exactly `POL` followed by eight digits. Missing, blank, or malformed ID: 400; valid nonexistent ID: 404; existing authorized record: 200. |
| 2 | What success response fields and representations apply? | Not Found until supplied by the human | `policyId` String; `customerId` String; `policyType` String; `coverageAmount` Decimal (INR); `premiumAmount` Decimal (INR); `policyStatus` String; `startDate` String (`YYYY-MM-DD`); `expiryDate` String (`YYYY-MM-DD`). |
| 2 | What authentication and ownership rules apply? | Not Found until supplied by the human | OAuth 2.0 Bearer; HTTPS behind an API gateway; customer-only access. Missing/invalid authentication: 401. Authenticated customer accessing another customer's policy: 403. |
| 2 | What data source, lookup, and integrity rules apply? | Not Found until supplied by the human | For this practice exercise only: relational table `insurance_policies`; unique `policy_id` lookup; return the exact record; map columns to response fields; verify ownership. |
| 2 | What database failure and retry behavior applies? | Not Found until supplied by the human | Database unavailable: 503; lookup timeout: 504; unexpected error: 500; retry transient read failure once; no database details or stack traces in responses. |
| 2 | What timeout limits, error-body schemas, and other operational targets apply? | Not Found unless supplied by the human | Request and database timeouts must be bounded; numeric values, error-body schemas, and unspecified operational targets remain Not Found. |
| 2 | Are the new answers verified production facts? | No; treat as exercise assumptions | No. All Round 2 contract details are authoritative assumptions for this practice exercise only, not verified production facts, and supersede conflicting Round 1 answers only for this exercise. |
| 3 | Should the OAuth principal role and customer identity contract be specified? | Keep `Not Found` and leave DR-1 open | Keep `Not Found`; leave DR-1 open. |
| 3 | Should source-column mappings and source types/nullability for `insurance_policies` be specified? | Keep `Not Found` and leave DR-2 open | Keep `Not Found`; leave DR-2 open. |
| 3 | Should Decimal JSON representation, precision/scale, and INR wire encoding be specified? | Keep `Not Found` and leave DR-3 open | Keep `Not Found`; leave DR-3 open. |
| 3 | Should database failure/source-exception classification be specified? | Keep `Not Found` and leave DR-4 open | Keep `Not Found`; leave DR-4 open. |
| New requirements intake — Round 1 | Should the approved insurance-API requirements artifact be replaced for this Jira story? | Treat Jira as authoritative, replace with new Draft requirements; discard unrelated insurance API content | Yes; human instructed us to continue using the supplied issue data. The old insurance API material is unrelated and must not be carried over. |
| New requirements intake — Round 1 | Which takes precedence: Jira’s `requests` runtime dependency or the repository’s standard-library-only rule? | Treat `requests` as a story-specific exception and document the conflict; do not edit project instructions | Accepted: use `requests` as a story-specific exception; document the conflict and leave project instructions unchanged. |
| New requirements intake — Round 1 | Should an existing output file, including default `REPO_SNAPSHOT.md`, be overwritten silently? | Yes | Accepted: yes. |
| New requirements intake — Round 1 | What README excerpt should be included? | First non-empty paragraph, whitespace-normalized, up to 300 characters | Accepted: first non-empty paragraph, whitespace-normalized, max 300 characters. |
| New requirements intake — Round 1 | What should “Recent activity” include? | Five newest commits with date, author, and message | Accepted: five newest commits with date, author, and message. |
| New requirements intake — Round 1 | What should the health checklist assess? | Presence of README, license, CI configuration, tests, and dependency manifest; mark present, missing, or `Not Found`, with no quality scoring | Accepted: assess those five items as present/missing/`Not Found`, without quality scoring. |
| New requirements intake — Round 1 | Which dependencies should be listed, and what should `--max-deps` default to? | Direct runtime dependencies from `requirements.txt` and `package.json` `dependencies`; sorted, capped at 20; exclude development dependencies; reject zero/negative values | Accepted: direct runtime dependencies from both manifests; sorted, default cap 20; exclude development dependencies; reject non-positive limits. |
| New requirements intake — Round 1 | How should archived/fork status affect behavior? | Note status in overview when applicable; do not change processing or exit behavior | Accepted: note status when applicable without changing processing or exit behavior. |
| New requirements intake — Round 1 | What retry guidance applies to rate-limit and network failures? | Do not automatically retry; exit 3 and show available reset/retry timing, otherwise generic retry-later warning | Accepted: no automatic retry; exit 3 with timing when available, otherwise retry-later warning. |
| New requirements intake — Round 1 | What credential-like README text must be redacted? | Redact values following recognizable password, token, secret, API-key, or private-key labels; never include matched values | Accepted: redact values following those recognizable labels and never include matched values. |
| Artifact-chain handling | May Stage 1 replace the existing Approved `docs/sdlc/requirements.md` with the requirements for this Jira story? | Stop and obtain explicit confirmation before replacing an Approved artifact | Yes. Human explicitly authorized replacing this file with a Draft for EPMCDMETST-77213. No other Approved artifact is authorized for replacement. |
| Architecture handoff — Round 1 | How should GitHub request-category accounting work for README and manifest content: are `/readme` and `/contents/*` calls API calls or two separate content fetches, and how can README plus both manifests fit within the stated limits? | No assumption may be added; preserve the request-budget ambiguity as `Not Found` until the human answers | Pending human answer. |
| Architecture approval — explicit split | The architecture must enforce the human-approved request limit, with no more than six API calls plus no more than two content fetches per run. | Use the explicit split: no more than six API calls plus no more than two content fetches per run. | Approved by human. |
| Stage 5 — T-10 dependency audit | Should pinned `requests==2.32.5` be updated to `requests==2.33.0`, including the T-10 dependency record, after `pip-audit` reported PYSEC-2026-2275? | Pending human answer. | Pending human answer. |

## Stage 5 — Round 1

| Question | Human answer |
|---|---|
| T-1 requires tests for package import and `python -m repodoc` startup, but its **Files touched** list does not include any pytest test module—only `tests/conftest.py`. The plan also requires each task’s tests to be written first, while prohibiting test changes outside that task’s file list. A test module is needed to satisfy both requirements without hiding test behavior in pytest configuration. May T-1 add a test file such as `tests/test_package.py` to its allowed files, or is another method preferred? | Approved: allow `tests/test_package.py` as part of T-1. |

## Stage 5 — T-9 Gate

| Question | Proposed default | Human answer |
|---|---|---|
| T-9 implementation passes its focused tests and coverage gate, but `tests/test_cli.py::test_valid_invocation_reaches_success_boundary` expects status 0 without mocked network I/O and now observes status 2. May T-9 add a narrow mock update to `tests/test_cli.py`, even though that file is outside the T-9 files list? | Pending human answer. | Fix the stale `tests/test_cli.py` expectation to match T-9 mocked network behavior; rerun `python -m pytest` and coverage, then stop for the batch gate. |
