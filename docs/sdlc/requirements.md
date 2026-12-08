# Requirements — EPMCDMETST-77213

Status: Approved

## Story summary

For this practice exercise, provide an authenticated customer-facing policy retrieval API. A customer submits a policy ID to `GET /api/v1/policies`; the service returns the matching policy if it exists and the authenticated customer is authorized to access it. The supplied human story input is authoritative for this exercise and supersedes conflicting statements in the previous version of this document and the existing QA log. These are approved practice assumptions, not verified production facts.

## Goals / Non-goals

### Goals

- Retrieve the exact insurance policy record identified by a policy ID.
- Return the specified policy fields for an existing policy when the requester is authorized.
- Apply the supplied validation, authentication, authorization, and error-status rules.

### Non-goals

- Creating, updating, or deleting policies.
- Defining additional response-body schemas, numeric timeout values, operational targets, or behavior beyond the supplied story input.
- Treating any practice assumption in this document as a verified production fact.

## Functional requirements

- **FR-1:** The API shall expose policy retrieval as `GET /api/v1/policies`, using the mandatory `policyId` query parameter and `application/json`.
- **FR-2:** The API shall accept a `policyId` only when it matches exactly `POL` followed by eight digits.
- **FR-3:** The API shall return HTTP 400 when `policyId` is missing, blank, or malformed.
- **FR-4:** For a well-formed `policyId` that does not identify an existing policy, the API shall return HTTP 404.
- **FR-5:** For an existing policy and an authorized requester, the API shall return HTTP 200 with the exact policy record identified by the requested ID.
- **FR-6:** A successful response shall contain these fields and types: `policyId` (String), `customerId` (String), `policyType` (String), `coverageAmount` (Decimal, INR), `premiumAmount` (Decimal, INR), `policyStatus` (String), `startDate` (String, `YYYY-MM-DD`), and `expiryDate` (String, `YYYY-MM-DD`).
- **FR-7:** Policy information shall be sourced from the `insurance_policies` relational database table, looked up by its unique `policy_id`, with columns mapped to the specified response fields.
- **FR-8:** The API shall verify that the authenticated customer is authorized to access the requested policy. An authenticated customer requesting another customer's policy shall receive HTTP 403.
- **FR-9:** The API shall return HTTP 401 when authentication is missing or invalid.
- **FR-10:** Access shall be limited to customers. The supplied input does not specify the response status for an authenticated non-customer; see Open questions.
- **FR-11:** The API shall return HTTP 503 when the database is unavailable, HTTP 504 when policy lookup times out, and HTTP 500 for an unexpected error.
- **FR-12:** The API shall retry a transient database read failure once.

## Non-functional requirements

- **NFR-1 — Security:** Deployment shall be behind an API gateway, HTTPS shall be mandatory, and authentication shall use an OAuth 2.0 Bearer token. The API shall enforce customer-only access and policy ownership authorization. Missing or invalid authentication shall result in HTTP 401; cross-customer policy access shall result in HTTP 403.
- **NFR-2 — Security / error disclosure:** Error responses shall not expose database details or stack traces. Error-body schemas are `Not Found`.
- **NFR-3 — Reliability:** A transient database read failure shall be retried once. Database unavailability, lookup timeout, and unexpected errors shall be reported using the statuses specified in FR-11.
- **NFR-4 — Performance:** Request and database timeouts shall be bounded. Numeric timeout values and performance targets are `Not Found`.
- **NFR-5 — Maintainability:** Additional maintainability requirements or measurable targets are `Not Found`.

## Acceptance criteria

- **AC-1 (FR-1, FR-2):** Given a request to `GET /api/v1/policies` with a `policyId` matching `POL` followed by exactly eight digits, When the request is submitted, Then the API shall process the request as an `application/json` policy retrieval request.
- **AC-2 (FR-3):** Given a request with a missing or blank `policyId`, When the request is submitted, Then the API shall return HTTP 400.
- **AC-3 (FR-2, FR-3):** Given a `policyId` that does not match exactly `POL` followed by eight digits, When the request is submitted, Then the API shall return HTTP 400.
- **AC-4 (FR-4):** Given a well-formed `policyId` with no matching policy, When an authorized customer submits the request, Then the API shall return HTTP 404.
- **AC-5 (FR-5, FR-6, FR-7):** Given an existing policy whose owner is the authenticated customer, When the customer requests that policy using its ID, Then the API shall return HTTP 200 with the exact matching record and all specified response fields, types, currency units, and date formats.
- **AC-6 (FR-8):** Given an authenticated customer and an existing policy belonging to a different customer, When the customer requests that policy, Then the API shall return HTTP 403.
- **AC-7 (FR-9, NFR-1):** Given a request with missing or invalid authentication, When the request is submitted, Then the API shall return HTTP 401.
- **AC-8 (FR-11, NFR-3):** Given that the database is unavailable, When a policy retrieval is attempted, Then the API shall return HTTP 503.
- **AC-9 (FR-11, NFR-4):** Given that policy lookup exceeds its bounded timeout, When the lookup times out, Then the API shall return HTTP 504.
- **AC-10 (FR-11, NFR-2):** Given an unexpected error during policy retrieval, When the API responds, Then it shall return HTTP 500 without database details or stack traces in the response.
- **AC-11 (FR-12, NFR-3):** Given a transient database read failure, When the API handles the failure, Then it shall make one retry of the read.
- **AC-12 (FR-10):** Given an authenticated non-customer, When that person requests a policy, Then access shall be denied; the response status is `Not Found`.
- **AC-13 (NFR-1):** Given a policy retrieval request, When it is served, Then deployment shall be behind an API gateway, use HTTPS, and require an OAuth 2.0 Bearer token.

## Q&A log

| Question | Answer |
|---|---|
| What endpoint and request contract apply? | For this practice exercise: `GET /api/v1/policies`, mandatory `policyId` query parameter, `application/json`. |
| What policy ID format and validation statuses apply? | Exactly `POL` plus eight digits. Missing, blank, or malformed IDs return 400; a well-formed nonexistent ID returns 404. |
| What are the success response fields and formats? | `policyId` String; `customerId` String; `policyType` String; `coverageAmount` Decimal (INR); `premiumAmount` Decimal (INR); `policyStatus` String; `startDate` String (`YYYY-MM-DD`); `expiryDate` String (`YYYY-MM-DD`). |
| What is the data source and retrieval rule? | For this practice exercise: relational table `insurance_policies`, lookup by unique `policy_id`, return the exact record, map columns to response fields, and verify ownership. |
| What authentication and authorization apply? | HTTPS behind an API gateway; OAuth 2.0 Bearer authentication; customer-only access. Missing/invalid authentication returns 401; an authenticated customer accessing another customer's policy returns 403. |
| What database and unexpected-error behavior applies? | Database unavailable: 503; lookup timeout: 504; unexpected error: 500; retry transient read failure once; do not expose database details or stack traces. |
| What numeric timeout values, error-body schemas, or operational targets apply? | `Not Found`; do not infer values or schemas. Request and database timeouts must be bounded. |
| Are prior Q&A answers that conflict with this story still applicable? | No. They are superseded for this practice exercise only; the new inputs are approved practice assumptions, not verified production facts. |

## Assumptions

- The human-supplied story input in the prompt is the complete authoritative source for this practice exercise and supersedes conflicting prior requirements and Q&A answers only for this exercise.
- The endpoint's `application/json` contract applies to the retrieval API; error-body schemas remain `Not Found`.
- “Customer-only access” means non-customers must be denied. The exact status for an authenticated non-customer is not supplied and is not inferred.
- Numeric timeout values, response error-body schemas, operational targets, and any other unspecified scope remain `Not Found`.
- These practice assumptions are not verified production facts.

## Open questions

- What status code should be returned to an authenticated non-customer, if such a request reaches the API?
- What numeric bounds apply to request and database timeouts?
- What error response-body schemas and measurable operational/performance targets, if any, are required?
