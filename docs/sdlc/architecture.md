# Architecture — EPMCDMETST-77213

Status: Approved
Produced by: Architect
Inputs: `docs/sdlc/requirements.md`, `docs/sdlc/design-review.md`

## Context and Constraints

This document describes the approved practice architecture for the EPMCDMETST-77213 policy retrieval API. The approved practice story requires a customer-facing, read-only `GET /api/v1/policies` endpoint. A customer supplies a mandatory `policyId` query parameter and receives the exact matching record when authorized.

These requirements are approved practice assumptions, **not verified production facts**. They supersede conflicting prior documents only for this exercise and must not be interpreted as evidence of a real insurance system's behavior.

The confirmed implementation constraints are:

- Endpoint: `GET /api/v1/policies`
- Mandatory query parameter: `policyId`
- Request media contract: `application/json`
- Policy ID format: exactly `POL` followed by eight digits
- Success: HTTP 200 with the eight specified policy fields
- Missing or malformed policy ID: HTTP 400
- Well-formed but nonexistent policy: HTTP 404
- Missing or invalid authentication: HTTP 401
- Authenticated customer requesting another customer's policy: HTTP 403
- Customer-only access; the status for an authenticated non-customer is Not Found
- Data source: `insurance_policies`, lookup by the unique `policy_id`
- Database unavailable: HTTP 503
- Lookup timeout: HTTP 504
- Unexpected error: HTTP 500
- One retry of a transient database read failure
- Deployment behind an API gateway with HTTPS and OAuth 2.0 Bearer authentication
- Error responses must not disclose database details or stack traces
- Numeric request/database timeout values and operational targets are Not Found
- Error response-body schemas are Not Found and are not approved by the requirements

No numeric timeout, availability, response-time, throughput, capacity, or error-body value is inferred.

### Repository and runtime constraints

The existing repository is a Python 3.11+ project. Standard-library dependencies are preferred; `pytest` is permitted for tests. The simplest design is a read-only modular monolith with an HTTP adapter, a policy retrieval service, and a relational-database adapter.

## Component Diagram

```mermaid
flowchart LR
    Client[Authenticated customer client]
    Gateway[API gateway - HTTPS and OAuth 2.0 Bearer]

    subgraph Service[Policy retrieval service]
        HTTP[HTTP adapter]
        Validate[Request validation]
        Authz[Customer-only authentication and ownership authorization]
        Query[Policy retrieval service]
        Retry[Transient-read retry controller]
        Repo[Relational policy repository]
    end

    DB[(insurance_policies table)]
    Observability[Redacted logs and metrics]

    Client -->|HTTPS GET /api/v1/policies?policyId=...| Gateway
    Gateway -->|Bearer token and authenticated principal context| HTTP
    HTTP --> Validate
    Validate -->|Missing or malformed policyId| HTTP
    Validate -->|Valid policyId and principal| Authz
    Authz -->|Customer-only and ownership decision| Query
    Authz -->|401 or 403| HTTP
    Query --> Retry
    Retry -->|One read attempt, retry transient failure once| Repo
    Repo -->|Parameterized policy_id lookup| DB
    DB -->|Matched record, no match, unavailable, or timeout| Repo
    Repo -->|Result or classified failure| Retry
    Retry -->|Policy record or classified outcome| Query
    Query -->|Matched record or 404/500/503/504 outcome| HTTP
    HTTP -->|HTTP response| Gateway
    Gateway -->|HTTPS response| Client

    HTTP -.-> Observability
    Authz -.-> Observability
    Query -.-> Observability
    Repo -.-> Observability
```

## Component Table

| Component | Responsibility | Inputs / Outputs | Requirement IDs covered |
|---|---|---|---|
| API gateway | Enforce HTTPS and OAuth 2.0 Bearer authentication at the external boundary; forward the authenticated principal context. Must not invent a customer claim format beyond what the OAuth practice setup supplies. | Input: client HTTPS request and Bearer token. Output: authenticated principal context or 401, and forwarded HTTP response. | FR-9, NFR-1 |
| HTTP adapter | Expose `GET /api/v1/policies`, accept `application/json`, parse `policyId`, and map application outcomes to the approved HTTP statuses. It must not invent an error-body schema. | Input: forwarded request/principal. Output: 200/400/404/401/403/500/503/504 as applicable, with undisclosed error details. | FR-1, FR-3, FR-4, FR-5, FR-6, FR-9, FR-11, NFR-2 |
| Request validation | Require `policyId` and accept only exactly `POL` plus eight digits. Blank and malformed values are 400. | Input: raw query parameter. Output: validated ID or missing/malformed classification. | FR-2, FR-3, AC-1, AC-2, AC-3 |
| Customer authentication/authorization | Require a valid customer principal, deny non-customer access, and compare the authenticated customer's identity with `customerId` for the matched policy. | Input: authenticated principal and policy owner. Output: customer-authorized, cross-customer 403, missing/invalid authentication 401, or pending non-customer denial outcome. | FR-8, FR-9, FR-10, NFR-1 |
| Policy retrieval service | Coordinate retrieval and ownership decisions, return the exact matched record, and classify no-match and failure outcomes. | Input: validated policy ID and principal. Output: exact policy record, no-match, authorization result, or classified database/unexpected failure. | FR-4, FR-5, FR-8, FR-11 |
| Transient-read retry controller | Perform the policy read and retry once only for a transient database read failure; preserve 503/504/500 classifications otherwise. | Input: repository read request. Output: final repository result after at most one retry. | FR-11, FR-12, NFR-3 |
| Relational policy repository | Read `insurance_policies` by unique `policy_id`, map the approved source values to the success fields, and isolate database exceptions. | Input: policy ID. Output: matched record/no-match or classified database unavailable/timeout/unexpected failure. | FR-7, FR-11, FR-12 |
| Relational database | Store and return the policy identified by `policy_id`. | Input: parameterized lookup. Output: source record or database failure. | FR-7 |
| Redacted observability | Record outcome classes and bounded operational diagnostics without database details, stack traces, secrets, or unnecessary policy/customer payload data. | Input: component outcomes and operational events. Output: redacted logs/metrics. | NFR-2, NFR-3, NFR-4 |

## Data Flow

```mermaid
sequenceDiagram
    participant C as Customer client
    participant G as API gateway
    participant H as HTTP adapter
    participant V as Request validation
    participant A as Customer authN/authZ
    participant Q as Policy retrieval
    participant R as Repository/retry
    participant D as insurance_policies

    C->>G: HTTPS GET /api/v1/policies?policyId=...
    G->>G: Validate OAuth 2.0 Bearer token
    alt Missing or invalid token
        G-->>C: HTTP 401
    else Valid token
        G->>H: Forward request and authenticated principal
        H->>V: Parse policyId
        alt Missing or blank
            V-->>H: Invalid
            H-->>G: HTTP 400
        else Malformed
            V-->>H: Invalid
            H-->>G: HTTP 400
        else Valid format
            V->>A: Valid policyId and principal
            A->>A: Verify customer role and authenticated identity
            alt Principal is not a customer
                A-->>H: Customer-only denial - status Not Found
                H-->>G: Approved pending status
            else Customer
                A->>Q: policyId and customer identity
                Q->>R: Read by unique policy_id
                R->>D: Lookup policy_id
                alt Existing policy
                    D-->>R: Exact source record
                    R-->>Q: Mapped policy record
                    Q->>A: Requested policy plus owner customerId
                    alt Authenticated customer is owner
                        A-->>H: Authorized
                        H-->>G: HTTP 200 with approved success fields
                    else Different customer
                        A-->>H: Forbidden
                        H-->>G: HTTP 403
                    end
                else No matching policy
                    D-->>R: No match
                    R-->>Q: Not found
                    Q-->>H: Not found
                    H-->>G: HTTP 404
                else Database unavailable
                    D-->>R: Unavailable
                    R-->>Q: 503 classification
                    Q-->>H: Database unavailable
                    H-->>G: HTTP 503
                else Lookup timeout
                    D-->>R: Timeout
                    R-->>Q: 504 classification
                    Q-->>H: Lookup timeout
                    H-->>G: HTTP 504
                else Unexpected error
                    R-->>Q: 500 classification
                    Q-->>H: Unexpected error
                    H-->>G: HTTP 500
                end
            end
        end
    end
    G-->>C: HTTPS response
```

Transient database read failures are submitted to the retry controller once; if the retry succeeds, normal matched/no-match authorization applies. A second failure uses the database failure classification, not a success or not-found response.

## Technology Choices

| Area | Choice | One-line rationale | Rejected alternatives |
|---|---|---|---|
| Language/runtime | Python 3.11+ with the existing application structure | Matches the repository and is sufficient for a read-only HTTP service. | Framework rewrite or microservices; unnecessary for the single retrieval use case. |
| HTTP implementation | Existing or standard-library HTTP adapter approach | Keeps the repository dependency-light and avoids introducing framework-specific contracts. | Third-party web framework with additional dependencies; rejected as not required by the practice requirements. |
| Database access | Parameterized SQL lookup on `policy_id` | Safely performs the exact unique-table lookup required by FR-7. | String-built SQL or full-table scans; rejected for correctness and security. |
| Resilience | One explicit retry only for transient database reads | Satisfies FR-12 without an unbounded retry loop. | Infinite/unbounded retries or no retry; rejected because neither satisfies the requirement exactly. |
| Timeout mechanism | Deployment-configured bounded request and database deadlines | FR/NFR-4 requires bounds without inventing numeric values. | Hard-coded guessed numbers or unbounded operations; rejected because numbers are Not Found and bounds are required. |
| AuthN/AuthZ | API gateway plus application customer-role/ownership checks | Keeps transport authentication at the gateway while preserving explicit customer-only and ownership policy. | Trusting client-supplied identity or omitting ownership checks; rejected under FR-8, FR-9, and NFR-1. |
| Observability | Redacted structured logs and outcome metrics | Supports diagnosis while satisfying error and secret disclosure constraints. | Raw payload, secret, or stack-trace logging; rejected under NFR-2. |
| Testing | `pytest` | Fits the permitted development dependency and supports contract and integration testing. | Additional test frameworks; rejected as unnecessary. |

## Error-Handling Strategy

- Missing or blank `policyId`: HTTP 400.
- Malformed `policyId`: HTTP 400.
- Well-formed ID that does not identify an existing policy: HTTP 404 after database lookup.
- Existing policy owned by authenticated customer: HTTP 200.
- Existing policy owned by another customer: HTTP 403.
- Missing or invalid OAuth Bearer authentication: HTTP 401.
- Authenticated non-customer: denied; the exact status is pending and remains Not Found.
- Database unavailable: HTTP 503.
- Policy lookup timeout: HTTP 504.
- Unexpected error: HTTP 500.
- A transient database read failure: retry once; only that single retry is allowed.
- Error response-body schemas: Not Found; no schema or example payload is approved.
- Error responses: do not expose database details or stack traces. Generic status handling may identify the outcome, but must not use a fabricated body contract.
- Numeric request and database timeout values: Not Found; implementation must obtain bounded approved configuration rather than guess values.
- Operational targets: Not Found; no response-time, availability, throughput, or capacity claim is made.

## Security Strategy

### Secret handling

- OAuth validation keys/secrets and database credentials shall be supplied by the approved deployment secret mechanism.
- Secrets shall not be committed to source control, configuration examples with real values, logs, metrics, or test fixtures.
- API gateway and database client configuration shall use least-privilege credentials and disable secret-bearing URLs or diagnostics.

### Input validation

- Require `policyId`; reject missing or blank values.
- Validate exact format `POL` followed by eight digits before database lookup.
- Encode the lookup as a parameterized query so the policy ID cannot alter query behavior.
- Preserve successful field types and formats: `policyId`, `customerId`, `policyType`, and `policyStatus` as String; `coverageAmount` and `premiumAmount` as Decimal currency amounts in INR; `startDate` and `expiryDate` as `YYYY-MM-DD` Strings.
- Do not infer additional request fields or accept them as part of an alternate approved contract.

### Authentication and authorization

- HTTPS and OAuth 2.0 Bearer authentication are mandatory at the API gateway.
- Missing or invalid authentication returns 401.
- The application shall enforce customer role/identity from the authenticated principal and shall not accept a user-provided customer ID as authority.
- An authenticated customer may retrieve only a policy whose `customerId` matches its authenticated identity; another customer's existing policy returns 403.
- Customer-only access applies; exact treatment of an authenticated non-customer is pending design/requirements resolution.
- This document records no numeric status for the non-customer case and does not infer one.

### Disclosure and privacy

- Database details and stack traces are prohibited in HTTP bodies and redacted observability output.
- Success responses contain only the exact approved policy fields.
- Raw Bearer tokens, secrets, full policy payloads, unnecessary customer identifiers, and database-sensitive details shall not be logged.
- These rules are approved practice requirements, not a verified production privacy assessment.

## Testing Strategy

- **HTTP validation:** test missing, blank, malformed, and valid-format policy IDs; assert 400 for missing/blank/malformed and 200/404 for the applicable approved success/no-match outcomes.
- **Success contract:** verify all eight success fields, exact names, String/Decimal/date types, INR units, and exact `YYYY-MM-DD` date formats.
- **Ownership:** test owner success 200, another customer's existing policy 403, missing/invalid authentication 401, and customer-only role behavior.
- **Non-customer:** test denial once the pending status is approved; do not assume a status before the decision.
- **Data lookup:** verify lookup by exact `policy_id`, exact source-record return, field mapping, and unique-record selection.
- **Database failures:** test unavailable as 503, lookup timeout as 504, unexpected exception as 500, and no sensitive details in response or logs.
- **Retry:** test one retry for a transient read failure and no additional retry; test retry success and final failure classifications.
- **Security:** test parameterized lookup behavior, secret-free logs, no stack/database disclosure, HTTPS/gateway enforcement, invalid token handling, and non-owner denial.
- **Gateway:** test Bearer token and principal forwarding at the gateway boundary.
- **Performance/NFR:** verify only that request and database operations are bounded after approved numeric configuration exists. Do not assert invented response-time, availability, throughput, or capacity targets.
- **Error bodies:** test only status and any future approved schema; no body schema shall be invented or claimed as approved.

## Requirement-to-Component Traceability

| Requirement / criterion | Gateway | HTTP adapter | Validation | AuthN/AuthZ | Retrieval | Retry/repository | Database | Observability |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FR-1 / AC-1 | X | X | X | | | X | X | |
| FR-2 / AC-1 / AC-3 | | X | X | | | X | X | |
| FR-3 / AC-2 / AC-3 | | X | X | | | | | |
| FR-4 / AC-4 | X | X | X | X | X | X | X | X |
| FR-5 / AC-5 | X | X | X | X | X | X | X | |
| FR-6 / AC-5 | | X | | | X | X | X | |
| FR-7 / AC-5 | | | | | X | X | X | |
| FR-8 / AC-6 | | X | | X | X | X | X | X |
| FR-9 / AC-7 | X | X | | X | | | | X |
| FR-10 / AC-12 | X | X | | X | | | | X |
| FR-11 / AC-8 / AC-9 / AC-10 | X | X | | | X | X | X | X |
| FR-12 / AC-11 | | | | | X | X | X | X |
| NFR-1 / AC-13 | X | X | X | X | | | | X |
| NFR-2 / AC-10 | X | X | | | X | X | X | X |
| NFR-3 / AC-8 / AC-9 / AC-11 | | X | | | X | X | X | X |
| NFR-4 / AC-9 | X | X | X | X | X | X | X | X |
| NFR-5 | X | X | X | X | X | X | X | X |

## Decisions Needed

1. **Authenticated non-customer status:** requirements say it shall be denied and leave the exact status code Not Found.
2. **Numeric timeout values:** request timeout and database/lookup timeout values remain Not Found.
3. **Error response bodies:** HTTP 400/401/403/404/500/503/504 response-body schemas remain pending design decisions and must not be invented.
4. **Operational targets:** measurable response-time, availability, throughput, capacity, and other operational targets remain Not Found.
5. **OAuth principal claims:** the deployment-specific mapping of Bearer token claims to customer role and customer identity is not specified.
6. **Database ownership mapping:** the exact source-column mapping for `customerId` and the remaining success fields is not enumerated beyond the required response contract.

These items remain unresolved; implementation must not treat proposed values or schemas as approved practice requirements.

## Changes since review

- Replaced the obsolete unauthenticated policy-ID-only design with the newly approved practice requirements: HTTPS, API gateway, OAuth 2.0 Bearer authentication, customer-only access, and ownership authorization.
- Corrected the policy-ID validation model to exactly `POL` plus eight digits with HTTP 400 for missing, blank, or malformed values.
- Added the exact success contract and mapped retrieval from `insurance_policies` by unique `policy_id`.
- Added explicit HTTP 401, 403, 404, 500, 503, and 504 handling and a one-retry transient database-read policy.
- Removed all invented numeric timeout values and operational targets; both remain bounded where required but Not Found for exact values.
- Explicitly prevented any inferred error response-body schema and labeled error bodies as pending design decisions.
- Added an explicit Not Found status decision for authenticated non-customer requests rather than guessing a status.
- Re-established requirement traceability across FR-1–FR-12 and NFR-1–NFR-5.
- Added practice-assumption labels throughout and retained traceability in tests and component responsibilities.
