# Architecture — EPMCDMETST-77213

Status: Draft

Produced by: Architect

Inputs: `docs/sdlc/requirements.md`

## Context and Constraints

The system is a cross-platform command-line utility that reads public or accessible GitHub repositories through the GitHub REST API and writes a deterministic Markdown snapshot. It must not clone repositories or mutate GitHub or local source repositories.

Confirmed constraints:

- Invocation: `python -m repodoc OWNER/NAME --output FILE --max-deps N`
- Supported runtime: Python 3.11 or later on Windows, macOS, and Linux
- Repository identity: exactly `OWNER/NAME`
- Optional authentication: `GITHUB_TOKEN`
- Required report sections: repository overview, README excerpt, documentation-health checklist, latest release, direct runtime dependencies, recent activity, and warnings
- Existing output files are silently overwritten
- No generation timestamp
- Maximum of six API calls plus two content fetches per run
- No automatic retry
- Exit status 2 for invalid slug, missing/private/inaccessible repository
- Exit status 3 for rate-limit or network failure
- Exit status 0 for successful, empty, and optional-data-failure cases
- Runtime dependency: pinned `requests`, audited with `pip-audit`

Repository guidance does not establish a framework or existing application structure. There is no source implementation yet, so the architecture favors a small modular Python package and avoids frameworks and persistence.

## Changes since review

- Resolved DR-1 with an explicit endpoint and budget plan: 5 maximum API calls and 2 maximum content fetches.
- Resolved DR-2 with repository-level versus optional 404 classification.
- Resolved DR-3 with fixed README, license, CI, test, and manifest detection rules.
- Resolved DR-4 with bounded newest-first commit retrieval and deterministic sorting.
- Resolved DR-5 with exact sensitive-name matching and credential-label grammar.
- Resolved DR-6 with executable coverage and dependency-audit quality gates.

## Component Diagram

```mermaid
flowchart LR
    Caller[CLI caller]

    subgraph Tool[repodoc modular CLI]
        CLI[CLI entry point]
        Validate[Slug and option validation]
        Budget[Request-budget controller]
        GitHub[GitHub REST client]
        Collect[Snapshot collector]
        Privacy[Redaction and sensitive-file detector]
        Manifest[Manifest parser]
        Render[Deterministic Markdown renderer]
        Writer[Output file writer]
    end

    API[GitHub REST API]
    FS[(Caller-selected output file)]
    Env[Environment GITHUB_TOKEN]

    Caller -->|OWNER/NAME, output, max-deps| CLI
    Env -.->|optional token| GitHub
    CLI --> Validate
    Validate -->|validated slug and options| Budget
    Budget -->|bounded read plan| GitHub
    GitHub <-->|REST requests and content responses| API
    GitHub -->|repository metadata and payloads| Collect
    Collect -->|README and file inventory| Privacy
    Collect -->|manifest text| Manifest
    Privacy -->|safe README excerpt and warnings| Render
    Manifest -->|sorted direct dependencies| Render
    Collect -->|overview, release, commits, health| Render
    Render -->|complete Markdown document| Writer
    Writer -->|overwrite| FS
    Writer -->|redacted outcome| CLI
    CLI -->|exit status and safe output| Caller
```

## Component Table

| Component | Responsibility | Inputs / Outputs | Requirement IDs covered |
|---|---|---|---|
| CLI entry point | Implements `python -m repodoc`, parses arguments, delegates execution, and maps outcomes to exit statuses. | Input: command-line arguments and `GITHUB_TOKEN`. Output: generated file or a safe process message and exit status. | FR-1, FR-4, FR-5, FR-14, FR-15, FR-16, NFR-1 |
| Slug and option validation | Reject malformed `OWNER/NAME` before HTTP and reject zero/negative `--max-deps`. | Input: raw slug and maximum. Output: validated values or status-2 validation failure. | FR-2, FR-10, AC-3, AC-8 |
| Request-budget controller | Centralizes call accounting and ensures no run exceeds the approved request categories; prevents retry. | Input: snapshot plan and request outcomes. Output: bounded next-request decisions and exhausted-budget classification. | FR-3, FR-15, NFR-3, AC-10, AC-12 |
| GitHub REST client | Sends read-only authenticated or unauthenticated REST requests, applies bounded network settings, and maps HTTP/API outcomes. | Input: endpoints and optional Bearer token. Output: parsed REST payload, 404/private classification, rate-limit/network classification, or optional-data failure. | FR-3, FR-4, FR-14, FR-15, FR-16, NFR-1, NFR-3 |
| Snapshot collector | Coordinates repository metadata, root inventory, README, optional release, commits, license/CI/test/manifest presence, and optional manifest content. | Input: validated slug and REST outcomes. Output: normalized snapshot data and warnings. | FR-5, FR-6, FR-8, FR-9, FR-11, FR-12, FR-16, NFR-4 |
| Redaction and sensitive-file detector | Redacts credential-like README values and identifies sensitive-looking root files without reading or exposing them. | Input: README text and root filenames. Output: redacted text, count-based warning, and no secret values or file content. | FR-7, FR-12, NFR-1, NFR-2, AC-5, AC-9 |
| Manifest parser | Extracts direct runtime dependencies from `requirements.txt` and `package.json`, excludes development dependencies, sorts, and applies the cap. | Input: manifest text and maximum. Output: sorted dependency names or manifest warnings/`Not Found`. | FR-10, AC-8 |
| Deterministic Markdown renderer | Builds all named report sections in a fixed order and normalizes all list/content ordering. | Input: normalized snapshot data and warnings. Output: Markdown containing no generation timestamp. | FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-13, AC-4, AC-15 |
| Output file writer | Writes the final document at the caller-selected path, replacing any existing file silently. | Input: rendered Markdown and output path. Output: file or a local I/O failure classification. | FR-5, AC-1, AC-2 |

## Data Flow

```mermaid
sequenceDiagram
    participant C as Caller
    participant CLI as CLI/validator
    participant B as Budget controller
    participant G as GitHub REST client
    participant S as Snapshot collector
    participant P as Privacy/redaction
    participant M as Manifest parser
    participant R as Markdown renderer
    participant W as Output writer

    C->>CLI: OWNER/NAME --output FILE --max-deps N
    CLI->>CLI: Validate slug and max-deps
    alt Invalid slug or limit
        CLI-->>C: Exit 2; no HTTP
    else Valid input
        CLI->>B: Start bounded read
        B->>G: API 1: repository metadata
        alt 404 or private/inaccessible
            G-->>CLI: Exit 2
        else Rate limit or network failure
            G-->>CLI: Exit 3; retry guidance
        else Repository available
            G-->>S: Metadata
            B->>G: API 2: recursive root/tree inventory
            B->>G: API 3: latest release
            B->>G: API 4: five newest commits
            B->>G: Content 1: README content
            opt requirements.txt exists
                B->>G: Content 2: requirements.txt raw text
            end
            opt package.json exists
                B->>G: API 5: package.json contents
            end
            G-->>S: Available payloads or 404/optional warnings
            S->>P: README text and root filenames
            P-->>S: Redacted excerpt and sensitive count
            S->>M: Manifest text
            M-->>S: Sorted capped direct dependencies
            S->>R: Normalized snapshot
            R->>W: Complete Markdown
            W-->>CLI: Write complete; silently overwrite
            CLI-->>C: Exit 0
        end
    end
```

### Fixed endpoint and budget plan

The implementation shall use the following bounded REST plan:

| Category | Maximum | Calls/content |
|---|---:|---|
| API calls | 5 | 1. `GET /repos/{owner}/{repo}` repository metadata. 2. `GET /repos/{owner}/{repo}/git/trees/{default_branch_sha}?recursive=1` recursive inventory. 3. `GET /repos/{owner}/{repo}/releases/latest` latest release. 4. `GET /repos/{owner}/{repo}/commits?per_page=5` commits. 5. `GET /repos/{owner}/{repo}/contents/package.json?ref={ref}` only when the recursive inventory proves `package.json` exists. |
| Content fetches | 2 | 1. `GET /repos/{owner}/{repo}/readme?ref={ref}` README content. 2. Raw or REST content for `requirements.txt` only when the recursive inventory proves it exists. |

This plan deliberately does not use GitHub tarballs, repository clones, code-search batch endpoints, or any endpoint that downloads a whole repository. README text and `requirements.txt` are the two content fetches; `package.json` is classified as an API call because it uses the REST contents endpoint. An empty or missing manifest skips its fetch. The same fixed category accounting applies even if GitHub redirects or encodes the content response.

The collector distinguishes fatal repository outcomes from optional endpoint and text failures. A repository metadata 404 or private/inaccessible response is fatal status 2. A 404 or payload failure on the release, README, commits, recursive inventory, or manifest endpoints is optional: it produces `Not Found` or a warning and does not change exit status. Root-inventory 404 is also a valid empty/unavailable inventory, not a fatal repository lookup. Empty repositories use `Not Found` for unavailable data and exit 0.

### Fixed health-check contract

The recursive inventory is the only source for health presence:

| Checklist item | Present | Missing | `Not Found` |
|---|---|---|---|
| README | A root or case-insensitive README file with basename `README` and extension `.md`, `.markdown`, `.txt`, or no extension; or a README with the `/readme` result | No recognized README path | Inventory unavailable, malformed, or repository empty |
| License | A root or case-insensitive file named `LICENSE`, `LICENCE`, `COPYING`, `COPYRIGHT`, or a name beginning `LICENSE.`/`LICENCE.`/`COPYING.` | No recognized license path | Inventory unavailable or malformed |
| CI | A path exactly under `.github/workflows/` with `.yml` or `.yaml` extension | No matching workflow path | Inventory unavailable or malformed |
| Tests | A root or descendant path whose directory/file segment is `test`, `tests`, `__tests__`, `spec`, or `specs`, or a filename matching `test_*.py`, `*_test.py`, `*.test.*`, or `*.spec.*` | No matching test path | Inventory unavailable or malformed |
| Dependency manifest | A root `requirements.txt` or root `package.json` | Neither manifest exists | Inventory unavailable or malformed |

Presence is name/type-only: no quality score or file-content quality assessment is performed. Inventory data does not imply that README or manifest content will be requested outside the fixed budget.

### Deterministic commit handling

The commits request shall ask for at most five commits using `per_page=5` and parse only date, author name/login, and message. Selected commits shall be sorted by normalized ISO-8601 UTC date descending, then author text ascending, then full message ascending, and finally SHA ascending as a stable final tiebreaker. Missing or invalid date, author, or message fields use `Not Found` for that field and emit one warning for the unavailable commit payload; SHA is used only for ordering and is not rendered. The final list shall contain at most five entries.

## Technology Choices

| Area | Choice | One-line rationale | Rejected alternatives |
|---|---|---|---|
| Language/runtime | Python 3.11+ | Directly matches the cross-platform CLI requirement and keeps the implementation small. | Java/.NET or compiled binaries; rejected as unnecessary for this utility. |
| HTTP client | `requests==2.32.5` pinned in runtime requirements | Is the reviewed, pinned story-mandated dependency and provides HTTPS, token headers, timeouts, and error handling. | `httpx` or an unpinned `requests`; rejected because the story specifies `requests`, and pinning enables audit reproduction. |
| CLI | Python `argparse` via `python -m repodoc` | Standard-library argument parsing is sufficient and needs no framework. | Click/Typer or a custom shell wrapper; rejected as unnecessary dependencies. |
| Markdown | Fixed string/template construction | A small, deterministic renderer avoids extra templating dependencies and timestamps. | HTML or templating frameworks; rejected as outside the report format. |
| Parsing | Python standard-library JSON/text parsing | `package.json` and `requirements.txt` need only bounded JSON and line parsing. | TOML/package-resolution libraries; rejected because transitive/development resolution is out of scope. |
| Testing | `pytest` with mocked `requests` | Provides coverage reporting and isolated tests without real network access. | Live API tests or unittest-only setup; rejected under NFR-6. |
| Dependency audit | `pip-audit` | Directly satisfies the pinned-runtime-dependency audit requirement. | Manual review or unverified lock checks; rejected because the audit requirement is explicit. |

## Error-Handling Strategy

- Before any HTTP request: validate the slug and `--max-deps`; invalid input returns exit 2 and no request.
- HTTP 404 or private/inaccessible repository metadata lookup: exit 2.
- 404 or missing data from release, README, commit, inventory, or manifest endpoints: warning/`Not Found` and exit 0; only the repository metadata lookup is fatal 404.
- Rate-limit responses: exit 3. Include `X-RateLimit-Reset` timing or Retry-After when available; otherwise emit a generic retry-later warning.
- Network failures/timeouts: exit 3 with a generic retry-later warning and no automatic retry.
- Empty repository: exit 0; unavailable fields use `Not Found`.
- Optional endpoint failure or invalid text: emit a warning, substitute `Not Found` where unavailable, and continue to exit 0.
- Local output-path failures are not specified as a repository outcome. The implementation must convert them to a safe non-success exit (a dedicated status is not specified) without exposing paths, token values, or stack traces.
- Repository metadata and every API payload are treated as untrusted. Invalid types, malformed JSON, or out-of-domain fields use warnings/`Not Found` rather than crashing or disclosing raw payloads.

## Security Strategy

### Secret handling

- Read `GITHUB_TOKEN` only from the environment and send it as an Authorization header only.
- Never include the token, Authorization header, environment data, matched README credential values, or sensitive-file contents in the report, warnings, process output, logs, or exceptions.
- Do not write credentials or real secret-looking test values into repository files or tests.
- The pinned `requests` dependency and any lock/configuration information shall be recorded for implementation and audited with `pip-audit`.

### Input and response validation

- Validate slug shape and reject path separators, whitespace, empty owner/name, or over-permitted characters before network use.
- Validate output path through `pathlib.Path`; do not pass shell commands or interpolate it into shell text.
- Validate HTTP status, JSON shape, UTF-8 text, and relevant string/list fields before use.
- Normalize README whitespace, select the first non-empty paragraph, and cap it at 300 characters after normalization and redaction.
- Apply README redaction after UTF-8 decoding and before paragraph truncation or warning construction. Recognize ASCII/Unicode case-insensitive labels bounded by start or whitespace/punctuation: `password`, `passwd`, `pwd`, `token`, `secret`, `api_key`/`api-key`/`apikey`, `private_key`/`private-key`/`privatekey`. A recognized label followed within the line by optional whitespace and `:=` or `:` shall redact the remainder of that whitespace-delimited value only. Quoted values may include spaces through the closing quote; otherwise the first whitespace-delimited value is replaced with `[REDACTED]`. Truncate after redaction and never retain matched values in intermediate warnings.
- Treat a lowercased filename basename as sensitive when it is exactly `.env` or begins `.env.`, exactly `id_rsa` or begins `id_rsa.`, ends `.pem` or `.key`, or matches a secret/key credential basename pattern `^(?:.*[_.-])?(?:secret|credential|password|token|private[_.-]?key)(?:[_.-].*)?$`. Inventory and count only; never use these paths for content fetches or expose their contents/names beyond the aggregate count.
- Reject path traversal and only access fixed, repository-relative API paths.

### Repository access

- Read-only REST methods only; no writes, releases, issue mutations, cloning, or remote modifications.
- API and content requests use bounded timeouts and at most the stated per-run budgets.
- No automatic retry for rate limits or network failures.

## Testing Strategy

- **No real network:** mock all HTTP/`requests` behavior and assert call counts and endpoints.
- **Budget:** assert the fixed plan never exceeds 5 API calls and 2 content fetches, including repositories containing both manifests, neither manifest, README 404, optional-release 404, and empty inventory. Assert no extra call or retry occurs after limits are reached.
- **CLI:** test supported invocation, malformed slug, invalid/negative max, silent overwrite, default 20, and 404/private exit 2.
- **Budget:** test exactly at and beyond both request limits, optional endpoint ordering, and no automatic retry.
- **Metadata and overview:** test archived/fork flags and all available/missing fields.
- **Health checklist:** test all combinations of README, license, CI, tests, and dependency-manifest presence, including `Not Found`.
- **README/privacy:** test paragraph selection, whitespace normalization, 300-character cap, each recognizable credential label, and token-free output.
- **Sensitive files:** test `.env`, `.pem`, `.key`, `id_rsa`, and alternate sensitive-looking names; assert no content request or disclosure.
- **Releases:** test present, missing, endpoint failure, and 404 without success failure.
- **Dependencies:** test `requirements.txt`, `package.json` runtime dependencies, sorted order, development exclusion, cap, default 20, malformed manifests, and combined/capped results.
- **Commits:** test five, fewer than five, missing author/date/message fields, newest ordering, and unavailable commits.
- **Determinism:** generate twice from unchanged fixtures and compare bytes; assert no timestamp.
- **Failures:** test rate limits with reset/Retry-After, generic network failure, private/404, empty repository, malformed payload/text, and local write failure.
- **Quality gates:** add pytest configuration with `--cov=repodoc --cov-report=term-missing --cov-fail-under=90`. The implementation workflow shall run `python -m pytest --cov=repodoc --cov-report=term-missing --cov-fail-under=90` and `python -m pip_audit -r requirements.txt`; `pip-audit` must pass for the pinned `requests` dependency.

## Requirement-to-Component Traceability

| Requirement / criterion | CLI/validation | Budget/client | Collector | Privacy | Manifest | Renderer/writer |
|---|---:|---:|---:|---:|---:|---:|
| FR-1 / AC-1 | X | | | | | X |
| FR-2 / AC-3 | X | X | | | | |
| FR-3 / AC-10 | | X | X | | | |
| FR-4 / AC-6 | X | X | | X | | X |
| FR-5 / AC-1 / AC-2 | X | | X | | | X |
| FR-6 / AC-4 | | X | X | | | X |
| FR-7 / AC-5 | | | X | X | | X |
| FR-8 / AC-7 | | X | X | | | X |
| FR-9 / AC-4 / AC-14 | | X | X | | | X |
| FR-10 / AC-8 | X | X | X | | X | X |
| FR-11 / AC-4 | | X | X | | | X |
| FR-12 / AC-9 | | X | X | X | | X |
| FR-13 / AC-15 | | | X | X | X | X |
| FR-14 / AC-11 | X | X | | | | |
| FR-15 / AC-12 | X | X | | | | X |
| FR-16 / AC-13 / AC-14 | X | X | X | X | X | X |
| FR-17 / AC-17 | X | X | | | | |
| NFR-1 / AC-6 | X | X | | X | | X |
| NFR-2 / AC-9 | | X | X | X | | X |
| NFR-3 / AC-10 / AC-12 | | X | X | | | |
| NFR-4 / AC-13 / AC-14 | X | X | X | X | X | X |
| NFR-5 | X | X | X | | X | X |
| NFR-6 / AC-16 | X | X | X | X | X | X |
| NFR-7 | X | X | X | X | X | X |
| NFR-8 / AC-17 | X | X | | | | X |

## Decisions Needed

None. The architecture resolves DR-1 with the fixed 5-API-call/2-content-fetch plan and does not infer any additional endpoint-category override.
