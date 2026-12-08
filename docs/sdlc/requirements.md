# Requirements — EPMCDMETST-77213
Status: Approved

Produced by: Requirements Analyst

Inputs: Jira story EPMCDMETST-77213 and approved human answers in `docs/sdlc/qa-log.md`

## Story summary

Provide a command-line tool that generates a deterministic Markdown documentation-health snapshot for a GitHub repository using the GitHub REST API, without cloning the repository. The report, `REPO_SNAPSHOT.md`, summarizes repository metadata, documentation-health checks, the latest release, direct runtime dependencies, recent activity, and relevant warnings.

## Goals / Non-goals

### Goals

- Accept a repository in `OWNER/NAME` form and generate a Markdown snapshot at a caller-selected output path.
- Collect the specified repository information through bounded, read-only GitHub API access.
- Protect optional GitHub credentials and avoid retrieving or disclosing sensitive-looking repository files or credential-like README content.
- Provide predictable exit behavior for invalid input, inaccessible repositories, API/network failures, and optional data gaps.

### Non-goals

- Cloning repositories, writing to GitHub, or otherwise modifying the remote repository.
- Listing transitive dependencies or development dependencies.
- Fetching sensitive-looking files such as `.env`, `.pem`, `.key`, or `id_rsa`.
- Assessing documentation quality beyond the specified presence checklist.
- Adding requirements for fields, report sections, or behaviors not specified in the story or accepted answers.

## Functional requirements

- **FR-1:** The tool shall be invokable as `python -m repodoc OWNER/NAME --output FILE --max-deps N`. It shall support Python 3.11 or later on Windows, macOS, and Linux.
- **FR-2:** The tool shall validate the `OWNER/NAME` argument before making any HTTP request. An invalid slug shall produce no HTTP request and exit with status 2.
- **FR-3:** The tool shall use the GitHub REST API to retrieve the repository information required for the report. It shall not clone the repository or perform remote writes. Across a run, it shall make no more than six API calls plus two content fetches.
- **FR-4:** The tool shall accept an optional `GITHUB_TOKEN` for API access. It shall never expose the token in the generated report, warnings, or error output.
- **FR-5:** On success, the tool shall generate Markdown at the selected output path, including repository overview, documentation-health checklist, latest release, direct runtime dependencies, recent activity, and warnings. It shall overwrite an existing output file silently.
- **FR-6:** The repository overview shall include available metadata and note archived or fork status when applicable, without changing processing or exit behavior based on those statuses.
- **FR-7:** The README section shall include its first non-empty paragraph, with whitespace normalized and the excerpt capped at 300 characters. Credential-like values following recognizable password, token, secret, API-key, or private-key labels shall be redacted; matched values shall not appear in the report or warnings.
- **FR-8:** The health checklist shall assess README, license, CI configuration, tests, and dependency manifest. Each item shall be represented as present, missing, or `Not Found`, without quality scoring.
- **FR-9:** The report shall include information about the latest release when available. Failure to retrieve this optional information shall produce a warning and shall not prevent successful report generation.
- **FR-10:** The report shall list sorted direct runtime dependencies found in `requirements.txt` and `package.json`'s `dependencies`. It shall exclude development dependencies and include no more than `--max-deps` entries. The default maximum shall be 20; zero or negative limits shall be rejected.
- **FR-11:** Recent activity shall contain the five newest commits, with each entry showing date, author, and message, when available.
- **FR-12:** The tool shall not fetch `.env`, `.pem`, `.key`, `id_rsa`, or other files identified as sensitive-looking. It shall only count such files for a warning, without fetching or exposing their contents.
- **FR-13:** Report content and list ordering shall be deterministic for the same source data. The report shall not include a generation timestamp.
- **FR-14:** An invalid repository slug, a 404, or a private/inaccessible repository shall result in exit status 2.
- **FR-15:** A rate-limit or network failure shall result in exit status 3, with available reset/retry timing or, if unavailable, a generic retry-later warning. The tool shall not automatically retry those failures.
- **FR-16:** An empty repository shall result in exit status 0 and use `Not Found` for unavailable report data. Optional endpoint failures and invalid text shall be reported as warnings and shall not prevent exit status 0.
- **FR-17:** The runtime dependency shall be `requests`, pinned to a version and audited with `pip-audit`. This is a story-specific exception to the repository's standard-library-only runtime dependency instruction; the instruction itself shall not be changed.

## Non-functional requirements

- **NFR-1 — Security:** The tool shall not disclose `GITHUB_TOKEN` in report content or process output. Credential-like README values shall be redacted, and sensitive-looking files shall not be fetched; their presence may be counted for a warning only.
- **NFR-2 — Security / privacy:** Repository access shall be read-only. Report content shall not include contents of sensitive-looking files or the credential values matched for README redaction.
- **NFR-3 — Reliability:** A run shall respect the maximum of six API calls plus two content fetches. Rate-limit and network failures shall not be automatically retried and shall use the specified exit status and retry guidance.
- **NFR-4 — Reliability:** Missing optional data, optional endpoint failures, invalid text, and empty repositories shall be handled with the specified warnings or `Not Found` values without treating them as fatal errors.
- **NFR-5 — Performance:** The story specifies a request-count limit but no response-time target. No additional response-time target is imposed.
- **NFR-6 — Maintainability / testability:** Automated tests shall make no real network requests, and test coverage shall be at least 90%.
- **NFR-7 — Compatibility:** The tool shall support Python 3.11 or later on Windows, macOS, and Linux.
- **NFR-8 — Dependency maintenance:** The pinned `requests` runtime dependency shall be audited with `pip-audit`; its use is the story-specific exception noted in FR-17.

## Acceptance criteria

- **AC-1 (FR-1, FR-5):** Given a supported Python environment, When the user invokes `python -m repodoc OWNER/NAME --output FILE --max-deps N`, Then the tool shall produce the requested Markdown report at `FILE`.
- **AC-2 (FR-5):** Given that the output path already exists, When a report is generated, Then the file shall be overwritten without prompting or emitting an overwrite warning.
- **AC-3 (FR-2, FR-14):** Given a malformed repository slug, When the command is run, Then it shall make no HTTP request and exit with status 2.
- **AC-4 (FR-3, FR-5, FR-6, FR-8, FR-9, FR-10, FR-11, FR-13):** Given a repository with available data, When the report is generated, Then it shall contain the overview, health checklist, latest release information, sorted direct runtime dependencies up to the configured cap, five newest commits with date/author/message, and warnings as applicable, without a generation timestamp.
- **AC-5 (FR-7, NFR-1):** Given a README containing a recognizable credential label and value, When its excerpt is included, Then the first non-empty paragraph shall be whitespace-normalized, capped at 300 characters, and the matched credential value shall not appear in the report or warnings.
- **AC-6 (FR-4, NFR-1):** Given a `GITHUB_TOKEN` is supplied, When any success or failure output is produced, Then the token shall not be exposed.
- **AC-7 (FR-8):** Given a repository with any combination of README, license, CI configuration, tests, and dependency manifest, When the health checklist is generated, Then each item shall be marked present, missing, or `Not Found`, with no quality score.
- **AC-8 (FR-10):** Given dependency manifests containing runtime and development dependencies, When the report is generated, Then it shall list only sorted direct runtime dependencies from the specified manifests, cap the list at `--max-deps`, use 20 when the option is omitted, and reject a zero or negative limit.
- **AC-9 (FR-12, NFR-2):** Given the repository root contains sensitive-looking files, When repository contents are examined, Then those files shall not be fetched and may only contribute to a count-based warning that does not disclose their contents.
- **AC-10 (FR-3, NFR-3):** Given any report-generation run, When GitHub API and content requests are counted, Then the total shall not exceed six API calls plus two content fetches.
- **AC-11 (FR-14):** Given the repository is not found or is private/inaccessible, When the command attempts to retrieve it, Then the command shall exit with status 2.
- **AC-12 (FR-15, NFR-3):** Given a rate-limit or network failure, When the command handles the failure, Then it shall not automatically retry, shall exit with status 3, and shall show available reset/retry timing or a generic retry-later warning.
- **AC-13 (FR-16, NFR-4):** Given the repository is empty, When the report is generated, Then unavailable data shall be represented as `Not Found` and the command shall exit with status 0.
- **AC-14 (FR-9, FR-16, NFR-4):** Given an optional endpoint fails or returned text is invalid, When report generation continues, Then the tool shall include a warning and exit with status 0.
- **AC-15 (FR-13):** Given unchanged source data, When the report is generated more than once, Then report content and ordering shall be deterministic and shall contain no generation timestamp.
- **AC-16 (NFR-6):** Given the automated test suite runs, When network-dependent behavior is tested, Then tests shall use no real network, and measured test coverage shall be at least 90%.
- **AC-17 (FR-17, NFR-8):** Given the runtime dependency is packaged, When dependency requirements are checked, Then `requests` shall be pinned and audited with `pip-audit`, with the repository's standard-library-only instruction left unchanged.

## Q&A log

| Question | Answer |
|---|---|
| What CLI, runtime, operating systems, and data source apply? | `python -m repodoc OWNER/NAME --output FILE --max-deps N`; Python 3.11+ on Windows, macOS, and Linux; GitHub REST API; no cloning. |
| What report content and request limits apply? | Markdown `REPO_SNAPSHOT.md` with overview, health checklist, latest release, dependencies, recent activity, and warnings; no more than six API calls plus two content fetches. |
| How should output overwrite and README excerpting work? | Silently overwrite existing output; include the first non-empty README paragraph, normalize whitespace, and cap it at 300 characters. |
| What does the health checklist assess? | README, license, CI, tests, and dependency manifest as present/missing/`Not Found`, with no quality scoring. |
| Which dependencies should be listed? | Sorted direct runtime dependencies from `requirements.txt` and `package.json` `dependencies`; exclude development dependencies; default maximum 20; reject non-positive limits. |
| What should recent activity include? | Five newest commits, each with date, author, and message. |
| What credential and sensitive-file protections apply? | Optional `GITHUB_TOKEN` must never be exposed; redact values following recognizable password, token, secret, API-key, or private-key labels; do not fetch `.env`, `.pem`, `.key`, `id_rsa`, or other sensitive-looking files; count only for a warning. |
| How should archived/fork status affect behavior? | Note the status when applicable; do not change processing behavior. |
| What retry and exit behavior applies? | No automatic retry for rate-limit/network failures; exit 3 and show available reset/retry timing or a generic retry-later warning. Invalid slug, 404, or private/inaccessible repository exits 2. |
| How should empty repositories and optional failures behave? | Empty repository exits 0 and uses `Not Found`; optional endpoint failures and invalid text produce warnings and exit 0. |
| What determinism and testing targets apply? | Deterministic output, no timestamp, tests with no real network, and at least 90% coverage. |
| Which runtime dependency policy applies? | Pin `requests` and audit it using `pip-audit`; treat this as a story-specific exception to the standard-library-only repository instruction and do not modify that instruction. |
| What Jira comments or linked pages provide additional requirements? | None were supplied; the authoritative Jira issue data states there are no comments or remote links. |
| Was replacement of the existing Approved requirements artifact authorized? | Yes. Replace only `docs/sdlc/requirements.md` with a Draft for EPMCDMETST-77213; do not overwrite any other Approved artifact. |

## Assumptions

- The human-supplied Jira issue summary, description, acceptance-criteria summary, and accepted answers are authoritative for this Draft; no Jira comments or linked pages add requirements.
- A private repository that cannot be accessed with the provided credentials is treated as inaccessible and exits 2, as specified by the supplied issue data.
- The default output filename is `REPO_SNAPSHOT.md` when no output path is otherwise supplied; the CLI still accepts the required `--output FILE` argument.
- “Six API calls plus two content fetches” means each category has its own limit for a run; no more than six API calls and no more than two content fetches are allowed.
- The story's `requests` dependency is a specific exception for this story only. The repository's standard-library-only instruction remains unchanged.
- No report layout beyond the named sections, field formats beyond the accepted answers, or additional behavior is inferred.
- Any unspecified behavior remains subject to the supplied exit, warning, and `Not Found` rules; no additional retries or scoring are assumed.

## Open questions

- Exact Markdown formatting and labels beyond the required report sections are not specified.
- The exact mechanism for recognizing sensitive-looking filenames and credential labels is not specified; the stated filename examples and label categories are the minimum required coverage.
- Exact API endpoint selection, pagination behavior, and field-level formatting for metadata, releases, and commits are not specified; the per-run request limits and required report content remain controlling.
- No response-time or repository-size target is specified.
