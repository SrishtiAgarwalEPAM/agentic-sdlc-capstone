# Architecture — EPMCDMETST-77213

Status: Approved
Produced by: Architect
Inputs: docs/sdlc/requirements.md, docs/sdlc/design-review.md

## Context and Constraints

The service is a read-only HTTP API for retrieving insurance policy details by policy ID. Confirmed behavior is:

- an existing policy returns HTTP 200;
- a missing policy ID returns HTTP 400;
- a malformed or unmatched policy ID returns HTTP 404;
- caller authentication and customer-ownership checks are not required.

The repository is a Python 3.11+ project. Project instructions require standard-library runtime dependencies and permit `pytest` only as a development dependency. The implementation must therefore remain dependency-free at runtime.

Confirmed constraints:

- NFR-1 requires HTTP exposure, but the exact method, route, parameter name, and protocol media types are `Not Found`.
- NFR-2 requires the successful fields, but response data types and formats are `Not Found`.
- NFR-3 performance, availability, reliability, and capacity targets are `Not Found`.
- FR-7 and BR-4 require an unauthenticated, policy-ID-only access model.
- The authoritative policy store, adapter interface, policy-ID syntax, field mappings, and store failure semantics are `Not Found`.
- Error response bodies are `Not Found` unless and until an approved contract supplies them.

No HTTP contract, policy-ID syntax, response schema, system of record, or NFR target is invented in this document.

## Component Diagram

```mermaid
flowchart LR
    Client[Customer or API client]

    subgraph Deployment[Supported deployment boundary - to be confirmed]
        Gateway[Optional existing gateway or reverse proxy]
        HTTP[HTTP adapter]
    end

    subgraph Service[Policy retrieval application]
        Validate[Request and policy-ID boundary]
        Query[Policy query service]
        Repo[Policy repository port]
        Adapter[Authoritative-store adapter]
    end

    Store[(Authoritative policy store - Not Found)]
    Observability[Redacted logs and metrics]

    Client -->|Retrieval request| Gateway
    Gateway -->|Forwarded request| HTTP
    HTTP --> Validate
    Validate -->|Missing ID| HTTP
    Validate -->|Malformed or unclassified ID| HTTP
    Validate -->|Policy ID| Query
    Query --> Repo
    Repo --> Adapter
    Adapter -->|Lookup contract - Not Found| Store
    Store -->|Matched, no-match, or failure| Adapter
    Adapter --> Repo
    Repo --> Query
    Query -->|Matched policy or classified outcome| HTTP
    HTTP -->|Confirmed 200/400/404 or unresolved 5xx proposal| Gateway
    Gateway --> Client
    HTTP -.-> Observability
    Query -.-> Observability
    Adapter -.-> Observability
```

The gateway is optional from the core-service perspective. This diagram does not assume that routing, TLS termination, or rate limiting is provided by a particular gateway.

## Component Table

| Component | Responsibility | Inputs / Outputs | Requirement IDs covered |
|---|---|---|---|
| HTTP adapter | Is the only transport-facing component. Parse the approved request shape, invoke the application, and translate application outcomes to confirmed HTTP statuses. It must not contain store logic or invent response fields. | Input: HTTP request. Output: `200` for matched, `400` for missing ID, `404` for malformed or unmatched IDs, and an unresolved 5xx-class proposal for dependency failure. | FR-1, FR-2, FR-3, FR-4, FR-5, NFR-1, NFR-2 |
| Request and policy-ID boundary | Enforce missing-ID handling and isolate policy-ID syntax when it becomes approved. Missing and malformed IDs must remain separate from store dependency failures. | Input: request representation. Output: missing-ID, malformed-ID, or policy-ID lookup request. | FR-3, FR-4, BR-1, BR-2 |
| Policy query service | Coordinate one lookup, reject any record that cannot be proven to belong to the requested ID, and return a classified outcome. It performs no authentication or customer-ID matching. | Input: policy ID. Output: matched policy, not-found, invalid/missing request, or dependency-failure outcome. | FR-1, FR-6, FR-7, BR-3, BR-4 |
| Policy repository port | Define a small read-only lookup contract that separates `matched`, `no match`, and `dependency failure`. It prevents store details and exceptions from crossing into HTTP logic. | Input: policy ID. Output: repository result classified into matched/no-match/dependency-failure. | FR-1, FR-4, FR-6, NFR-5 |
| Authoritative-store adapter | Own all conversion required by the approved store contract. It performs the lookup, maps fields only under the approved mapping, and normalizes transport/store errors into repository outcomes. | Input: repository lookup request. Output: matched source record, no-match, or dependency-failure. | FR-1, FR-5, FR-6, NFR-2, NFR-5 |
| Authoritative policy store | `Not Found`: the human-approved system of record for policy details. No local copy or cache is assumed. | Input: store-specific policy lookup. Output: store-specific record, no-match, or failure. | FR-1, FR-6 |
| Optional gateway/deployment edge | May provide routing, TLS, network controls, and operational gateway policies. Its presence and capabilities are not required by core retrieval behavior and must not define the API contract. | Input: client request. Output: forwarded request or deployment-generated response. | NFR-1, NFR-4 |
| Redacted observability | Record outcome class, latency, and correlation context without policy payloads, policy IDs, secrets, or unnecessary customer identifiers. | Input: classified application events. Output: redacted logs and metrics. | NFR-3, NFR-4, NFR-5 |

## Data Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant H as HTTP adapter
    participant V as Request/ID boundary
    participant Q as Policy query service
    participant R as Repository port
    participant A as Authoritative-store adapter
    participant S as Authoritative store

    C->>H: Retrieval request
    H->>V: Parse and classify request
    alt Policy ID missing
        V-->>H: Missing
        H-->>C: HTTP 400
    else Policy ID malformed
        V-->>H: Malformed
        H-->>C: HTTP 404
    else Policy ID supplied for lookup
        V->>Q: Policy ID
        Q->>R: Read by policy ID
        R->>A: Repository lookup
        A->>S: Store-specific lookup
        alt Matched record
            S-->>A: Source record
            A-->>R: Matched source record
            R-->>Q: Matched record
            Q-->>H: Approved policy fields
            H-->>C: HTTP 200
        else No matching record
            S-->>A: No match
            A-->>R: No match
            R-->>Q: No match
            Q-->>H: Not found
            H-->>C: HTTP 404
        else Timeout, unavailable store, or unexpected store failure
            S-->>A: Failure or timeout
            A-->>R: Dependency failure
            R-->>Q: Dependency failure
            Q-->>H: Dependency failure
            H-->>C: 5xx proposal - final status/body Not Found
        end
    end
```

This sequence is intentionally independent of HTTP syntax and response representation. Exact request parsing and serialization remain at the unresolved HTTP-contract boundary.

## Implementation Boundaries

1. **Unknown HTTP contract stays outside domain logic.** The HTTP adapter owns transport parsing and serialization. The query service receives only a policy-ID value and returns domain outcomes.
2. **Unknown policy-ID syntax stays in the boundary.** Until an approved syntax exists, no implementation may fabricate format checks or treat all strings as malformed. Once approved, the boundary may return malformed-ID versus missing-ID classifications.
3. **Unknown store contract stays behind the repository port.** The service and HTTP adapter must not know store URLs, SDK types, source field names, or transport exceptions.
4. **Unknown response schema stays in a model updated by the approved schema.** Field names and types shall not be guessed. The HTTP adapter must include only the approved success fields.
5. **Data integrity is enforced at the match boundary.** The query service and/or adapter must verify that returned fields belong to the same policy ID used for lookup. The approved store mapping determines how this is proven.
6. **No side effects are allowed.** The implementation has read-only methods and contains no create, update, delete, cache, or mutation behavior.

## Technology Choices

| Area | Choice | One-line rationale |
|---|---|---|
| Language/runtime | Python 3.11+ | Matches repository project constraints and standard runtime availability. |
| HTTP implementation | Python standard-library HTTP server APIs | Satisfies HTTP exposure without prohibited third-party runtime dependencies. |
| Serialization | A standard-library representation adapter | Keeps transport conversion dependency-free; the exact media type and schema remain `Not Found`. |
| Architecture | Modular monolith | Provides concrete HTTP, application, repository, and adapter boundaries with less operational complexity than separate services. |
| Testing | `pytest` | It is the only permitted development dependency and supports unit and HTTP-level tests. |
| Configuration/secrets | Approved environment/deployment mechanism | Avoids committed secrets; concrete variable and secret names are `Not Found`. |

Rejected alternatives:

- Third-party web or HTTP frameworks: rejected because the repository prohibits third-party runtime dependencies.
- Microservices: rejected because independent scaling or ownership has not been required.
- A local policy cache or copy: rejected until the authoritative store and consistency rules are known.
- Authentication or ownership authorization: rejected because FR-7 and BR-4 explicitly require no such checks.
- Invented HTTP, ID, schema, store, gateway, or NFR behavior: rejected because NFR-5 requires unknown operational decisions to remain `Not Found`.

## Error-Handling Strategy

- Missing policy ID: `HTTP 400`.
- Malformed policy ID: `HTTP 404`, once approved syntax exists.
- Unmatched policy ID: `HTTP 404`.
- Successful lookup: `HTTP 200` with the approved required fields.
- Store timeout, unavailable store, or unexpected store failure: a dependency-failure outcome that is not converted into 404 or 200.
- **5xx proposal:** the implementation may initially map dependency failures to a single generic server-failure response class, with no success details. The exact 5xx status and response body are `Not Found` and require human approval. This proposal does not choose a final status or invent an error schema.
- If the store contract identifies additional failure classes, the adapter shall classify each separately rather than expose transport-specific exceptions.
- Internal exceptions and store details shall not appear in client responses.
- Error bodies remain `Not Found`; implementation must not silently invent an undocumented body for 400, 404, or 5xx.
- Timeout/retry behavior has no approved NFR and therefore remains `Not Found`. No retry loop or timeout value may be invented in implementation.

## Security Strategy

### Secret handling

- Store credentials and future service-to-store secrets shall come from the approved deployment secret mechanism or environment configuration.
- No secret or default credential shall be committed to source or test fixtures.
- Logs and metrics shall exclude secrets, full policy payloads, and unnecessary identifiers.

### Input validation

- Parse only the approved request shape and reject missing IDs as 400.
- Apply only a human-approved policy-ID syntax; do not infer a format.
- Bound request handling as supported by the deployment. Concrete limits are `Not Found`.
- Do not log raw request payloads or policy identifiers.

### Access and privacy

The required access model is unauthenticated and policy-ID-only. Authentication and customer-ID ownership checks must not be silently introduced. Because this exposes customer-linked insurance information, explicit product/privacy authorization is required before production. A denial of that approval requires new authentication/ownership requirements rather than an implementation workaround.

Where supported by the deployment, use TLS, least-privilege store credentials, and gateway or network controls. Core behavior remains independently testable and is not dependent on any gateway’s availability.

## Testing Strategy

- **Boundary unit tests:** missing-ID classification; malformed-ID cases only after syntax approval; matching/no-match/dependency-failure separation.
- **HTTP contract tests:** 200 for a matched ID, 400 for missing ID, 404 for malformed or unmatched ID, and the approved 5xx mapping once approved. Exact route, media type, and final bodies are test hooks, not assumptions.
- **Success schema tests:** assert the exact approved set and types of the eight fields. Until NFR-2 is approved, tests shall use contract fixtures and shall not guess field formats.
- **Repository/adapter tests:** separate no-match from dependency failure; verify store lookup uses the requested ID; verify approved source-to-response mapping; verify returned fields correspond to the requested record.
- **Dependency-failure tests:** deterministic timeout/unavailable/unexpected-exception fixtures must yield one dependency-failure outcome and not 404. Assert the proposed HTTP server-failure class once the final status/body is approved.
- **No-authentication tests:** a valid ID succeeds without a caller identity or customer-match check.
- **Security tests:** no secret values or policy payloads in logs; no authentication/ownership requirement added accidentally.
- **Gateway/deployment tests:** core HTTP behavior runs in the absence of a gateway. Gateway tests, if present, verify routing/TLS/rate-limiting assumptions only and are conditional on the supported deployment contract.
- **Table-driven policy-ID tests:** one row per approved malformed format, unmatched ID, and matched ID.
- **NFR tests:** latency, availability, reliability, and capacity tests remain `Not Found` until measurable targets are approved; the suite shall not invent thresholds or claim an SLO.

## Requirement-to-Component Traceability

| Requirement / criterion | HTTP adapter | Request/ID boundary | Query service | Repository/adapter | Authoritative store | Gateway/edge | Observability |
|---|---:|---:|---:|---:|---:|---:|---:|
| FR-1 | X | X | X | X | X | X | |
| FR-2 / AC-1 | X | X | X | X | X | X | X |
| FR-3 / BR-1 / AC-4 | X | X | | | | X | X |
| FR-4 / BR-2 / AC-2 / AC-3 | X | X | X | X | X | X | X |
| FR-5 / AC-5 | X | | X | X | X | | |
| FR-6 / AC-6 | X | X | X | X | X | | |
| FR-7 / BR-4 / AC-7 | X | | X | X | X | X | X |
| NFR-1 | X | X | | | | X | |
| NFR-2 | X | | X | X | X | | |
| NFR-3 | | | | | | | X |
| NFR-4 | X | X | X | X | X | X | X |
| NFR-5 | X | X | X | X | X | X | X |

## Changes since review

- Changed Status from `Approved` to `Draft`.
- DR-1: kept exact HTTP method, route, parameter name, media types, and response schema as `Not Found`; moved transport parsing into an isolated HTTP adapter and added contract-test placeholders instead of inventing a route or schema.
- DR-2: isolated the store behind a repository port and authoritative-store adapter; documented that the store, interface, lookup semantics, mappings, and failure outcomes require human confirmation.
- DR-3: added a proposed generic 5xx server-failure class for dependency failures while explicitly leaving the final status and body `Not Found`; added deterministic timeout/unavailable/unexpected-exception test requirements and did not invent NFR thresholds.
- DR-4: retained unauthenticated, policy-ID-only access and added a production release gate for explicit product/privacy approval.
- DR-5: expanded testability boundaries with table-driven malformed-ID cases, exact approved-schema assertions, no-match-versus-dependency-failure tests, and post-confirmation 5xx contract tests.
- DR-6: removed gateway dependence from core behavior and made gateway routing/TLS/rate limiting conditional on a human-confirmed supported deployment; core retrieval remains directly testable without a gateway.

## Decisions Needed

1. **Not Found — exact HTTP contract:** HTTP method, path, policy-ID parameter name, media types, and success/error response schemas.
2. **Not Found — policy-ID syntax:** valid and malformed format or validation rule.
3. **Not Found — response field types/formats:** approved types and formats for policy ID, customer ID, policy type, coverage amount, premium amount, status, start date, and expiry date.
4. **Not Found — authoritative store:** system of record, lookup interface, field mappings, and store failure semantics.
5. **Not Found — NFR targets:** latency, availability, reliability, capacity, timeout/retry policy, and 5xx behavior.
6. **Not Found — error response bodies:** whether 400, 404, and 5xx return bodies and, if so, their exact media type/schema.
7. **Not Found — supported deployment assumptions:** whether an existing gateway is mandatory or optional, and whether routing/TLS/rate limiting are supplied by it.
8. **Not Found — privacy/product approval:** explicit authorization for unauthenticated policy-ID-only retrieval of customer-linked insurance data.

No confirmed requirement is contradicted. The blocker items remain unresolved and require human confirmation rather than architectural guesswork.
