# High-Level Architecture: Insurance Policy Details API

## Context and decisions

This is a proposed reference architecture for Jira story [EPMCDMETST-77213](https://jiraeu.epam.com/browse/EPMCDMETST-77213), based on [docs/requirements.md](docs/requirements.md). It is not an implementation plan, and the technology choices below are recommendations rather than existing project decisions.

The requirements define retrieval by policy ID, the eight response fields, HTTP 200/400/404 behavior, and clarified unauthenticated access without an ownership check. They do not define the current policy system of record, endpoint path, response field formats, or performance and availability targets. Confirm those before implementation.

## 1. Architecture style

- **Stateless REST API**, deployed as a **modular monolith** for this focused, read-only capability.
- **Layered / ports-and-adapters organization:** HTTP transport, application service, policy repository interface, and a persistence adapter remain separate. This keeps the API independent of whether the policy system of record is a local database or an existing enterprise service.
- Avoid introducing microservices or a data-copying integration for this single use case unless existing platform constraints require them.

## 2. Recommended technology stack

| Area | Recommendation | Justification |
|---|---|---|
| API service | Java 21 LTS, Spring Boot 3.x, Spring MVC | Mature HTTP and dependency-injection support, straightforward modular service boundaries, and broad operational support. |
| API contract | HTTPS REST with JSON; document with OpenAPI 3.1 | Common client interoperability and a reviewable contract. JSON and exact field formats are recommendations only; confirm them because the requirements leave formats open. |
| Persistence | Adapter to the existing authoritative policy store; if a new relational store is needed, PostgreSQL | Avoids duplicating policy data. PostgreSQL supports indexed key lookups and transactional integrity if the capability owns a new store. |
| Edge | Existing managed API gateway or reverse proxy plus load balancer | Centralizes TLS termination, request-size limits, rate limiting, and routing without coupling the service to a cloud vendor. |
| Operations | OpenTelemetry-compatible traces/metrics and centralized structured logs | Supports request correlation, dependency-failure diagnosis, and service monitoring without logging full policy payloads. |

No application framework, database, cloud provider, or deployment platform is established by the repository or the story; treat this stack as a starting recommendation.

## 3–4. Major components and responsibilities

1. **Consumer** — submits a policy-details request. As clarified, the endpoint does not require the caller to authenticate.
2. **API gateway / reverse proxy** — accepts HTTPS traffic, applies transport-level protections and configured rate limits, and forwards requests to healthy API instances. It does not provide authentication for this endpoint.
3. **Policy Details API** — exposes the HTTP contract, checks that the policy ID parameter is present, maps outcomes to HTTP status codes, and serializes successful results.
4. **Policy Query Service** — coordinates a single read by policy ID and maps a found policy to the response fields. It performs no customer-ownership check, in accordance with the clarification.
5. **Policy Repository** — persistence port and adapter that retrieves a policy by its ID from the authoritative data source. It distinguishes “not found” from dependency or infrastructure failures.
6. **Authoritative Policy Store** — existing policy system of record, or a proposed relational store if no suitable source exists. It holds the policy ID and the attributes needed for the response.
7. **Observability** — captures request counts, latency, status codes, dependency health, and correlation IDs. Logs exclude policy response bodies and sensitive identifiers where not needed.

## 5. Proposed API endpoint

Because a missing ID must produce HTTP 400, use a required query parameter rather than a path segment whose absence would normally fail route matching:

```http
GET /api/v1/policies?policyId={policyId}
Accept: application/json
```

The route and JSON media type are proposed, not specified by Jira. Successful response fields are:

```json
{
  "policyId": "...",
  "customerId": "...",
  "policyType": "...",
  "coverageAmount": "...",
  "premiumAmount": "...",
  "policyStatus": "...",
  "startDate": "...",
  "expiryDate": "..."
}
```

The ellipses deliberately leave field types and representations open (see OQ-002). Do not treat this example as a finalized schema.

| Condition | Required result |
|---|---|
| Existing policy ID | `200 OK`, with the eight required policy fields |
| Missing `policyId` | `400 Bad Request` |
| Malformed ID or ID with no matching policy | `404 Not Found` |

The requirements specify status codes but do not define error response bodies. Any body format must be agreed separately.

## 6. Database design

Prefer querying the existing authoritative policy store through the repository adapter rather than maintaining a second copy.

If a new relational store is required, the minimum logical record is:

| Attribute | Purpose |
|---|---|
| `policy_id` | Lookup key; unique and indexed (primary key if this store owns policy identity) |
| `customer_id` | Response field; no caller matching is performed under the current clarified requirement |
| `policy_type` | Response field |
| `coverage_amount` | Response field |
| `premium_amount` | Response field |
| `policy_status` | Response field |
| `start_date` | Response field |
| `expiry_date` | Response field |

Column types, precision, nullability, constraints, identifier syntax, and date/currency formats are intentionally unresolved until OQ-001 and OQ-002 are answered. This is a conceptual model, not a physical schema or migration.

## 7. Data flow

1. Consumer sends `GET /api/v1/policies?policyId=...` over HTTPS.
2. Gateway applies transport protections and forwards the request; it does not demand caller authentication for this endpoint.
3. API checks for a missing ID. If missing, it returns `400`.
4. Policy Query Service sends a read-only lookup through the repository. Malformed IDs and IDs with no record both map to `404`; the exact syntax check depends on OQ-001.
5. For a match, the service maps that record’s eight required attributes into the response. No customer ownership comparison is made.
6. API returns `200` with the policy details. It records status, latency, and correlation data without logging the response payload.

## 8. Security considerations

- **Material risk / explicit requirement:** The endpoint returns customer-linked insurance information without authentication or ownership verification. A policy ID alone grants access. Policy IDs should not be treated as authorization credentials; guessing or discovering IDs could expose records.
- The architecture honors the clarified requirement, but this access model should receive explicit business, privacy, and security approval before production. If that model is not approved, the requirement must change to add authentication and authorization; do not silently add an ownership check in implementation.
- Use TLS in transit, least-privilege service credentials to the data store, managed secrets, network restrictions, and encryption at rest where supported.
- Apply configurable rate limits and abuse monitoring at the edge. These controls reduce automated enumeration risk but do not replace authorization.
- Avoid logging response bodies, customer details, or raw policy IDs. Use a correlation ID and redact or hash identifiers where operationally adequate.
- Avoid revealing additional details in 404 responses; keep malformed and nonexistent IDs indistinguishable as required by their shared status code.

## 9. Error handling strategy

- Missing `policyId` → `400`; malformed or unmatched ID → `404`, as required.
- A repository timeout or unavailable data source must not be reported as `404`. Return an appropriate server/dependency failure (for example, `503 Service Unavailable`) and record diagnostics with the request correlation ID.
- Unexpected server failures should produce a generic `500` response. Do not expose stack traces, SQL errors, or internal topology to callers.
- Since Jira and clarification specify only the 400/404 status codes and leave error bodies unspecified, keep the body contract undecided. Any proposed 5xx body/status conventions also require API-contract agreement.
- Emit metrics for status class and dependency outcome; exclude sensitive payloads from logs and traces.

## 10. Scalability and performance

- Keep API instances stateless so they can be horizontally scaled behind the gateway/load balancer.
- Index the authoritative store by `policy_id`; use bounded connection pools and query timeouts.
- Do not add a cache initially: policy freshness requirements are unknown, and caching customer-linked data creates additional exposure and invalidation concerns. Consider caching only after freshness, privacy, and invalidation rules are agreed.
- Add replicas or read scaling only if supported by the authoritative store and acceptable consistency is established.
- Instrument latency, throughput, error rates, and database health. No numeric service targets are stated; define and validate them before sizing or claiming an SLO (OQ-003).

## Mermaid component diagram

```mermaid
flowchart LR
    C[Consumer]

    subgraph Edge[Public edge]
        G[API gateway / reverse proxy<br/>HTTPS, limits, routing]
    end

    subgraph Service[Insurance Policy Management API]
        H[HTTP API<br/>GET policy details]
        Q[Policy Query Service]
        R[Policy Repository adapter]
        O[Observability<br/>metrics, traces, redacted logs]
    end

    DB[(Authoritative Policy Store)]

    C -->|HTTPS request with policyId| G
    G -->|Forward request; no caller auth required| H
    H -->|Validate presence and map HTTP outcomes| Q
    Q -->|Read by policy ID| R
    R -->|Read-only lookup| DB
    DB -->|Policy record or not found| R
    R --> Q
    Q -->|Mapped policy fields or not found| H
    H -->|200, 400, or 404| G
    G --> C

    H -.-> O
    Q -.-> O
    R -.-> O
```

## Decisions requiring confirmation before implementation

- Confirm endpoint path and JSON contract, including all response field types and formats.
- Define policy ID syntax so malformed IDs can be distinguished consistently.
- Identify the authoritative policy store and its consistency/freshness expectations.
- Obtain explicit approval for unauthenticated, policy-ID-only access to customer-linked policy data.
- Set measurable latency, availability, and capacity targets.