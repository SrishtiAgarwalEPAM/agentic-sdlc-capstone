# Requirements — EPMCDMETST-77213

Status: Approved
Produced by: Requirements Analyst
Inputs: Jira story EPMCDMETST-77213

## State reconciliation

This artifact preserves the approved confirmed behavior previously recorded for the Requirements stage. A later Change Requested state concerned proposed HTTP and store contracts; proposals are not treated as confirmed requirements. The requirements remain pending reconciliation until owner-approved contracts are incorporated.

## Story Summary

The Insurance Policy Management API shall allow customers to retrieve insurance policy details by policy ID. A valid existing policy ID shall return HTTP 200 with policy information. Invalid or missing policy IDs shall produce HTTP 404 or HTTP 400 respectively.

**Source:** Jira story [EPMCDMETST-77213](https://jiraeu.epam.com/browse/EPMCDMETST-77213), priority High, status Open.

## Goals / Non-goals

### Goals

- Enable retrieval of insurance policy details through the Insurance Policy Management API.
- Return a clear HTTP success or failure status for policy retrieval attempts.
- Return the policy fields associated with the requested policy ID.

### Non-goals

- Creating, updating, or deleting insurance policies.
- Requiring authentication or verifying that the requester owns or matches the policy customer.
- Defining endpoint technology, policy storage, or external system integration.

## Functional Requirements

- **FR-1:** The API shall accept a policy ID retrieval request and return policy details when the supplied ID identifies an existing policy.
- **FR-2:** The API shall return HTTP 200 with policy information for a valid existing policy ID.
- **FR-3:** The API shall return HTTP 400 when no policy ID is supplied.
- **FR-4:** The API shall return HTTP 404 when the supplied policy ID is malformed or does not identify an existing policy.
- **FR-5:** A successful response shall include policy ID, customer ID, policy type, coverage amount, premium amount, policy status, start date, and expiry date.
- **FR-6:** The returned policy details shall correspond to the policy identified by the requested policy ID.
- **FR-7:** The retrieval endpoint shall not require caller authentication and shall not verify that the caller's customer ID matches the policy's customer ID.

## Non-Functional Requirements

- **NFR-1:** The API shall expose the retrieval behavior over HTTP. The exact protocol details are `Not Found`.
- **NFR-2:** Response field data types and formats shall be `Not Found` until an approved schema is provided.
- **NFR-3:** Performance, availability, reliability, and capacity targets shall be `Not Found` until approved service targets are provided.
- **NFR-4:** Security controls shall not contradict the confirmed unauthenticated, policy-ID-only access model. Authentication and ownership authorization are out of scope.
- **NFR-5:** Missing or unknown operational configuration shall be represented or documented as `Not Found`; it shall not be invented.

## Acceptance Criteria

- **AC-1 (FR-2):** Given an existing policy with a valid policy ID, When a customer requests policy details, Then the API shall return HTTP 200 with policy information.
- **AC-2 (FR-4):** Given a malformed policy ID, When a customer requests policy details, Then the API shall return HTTP 404.
- **AC-3 (FR-4):** Given a well-formed policy ID that does not identify an existing policy, When a customer requests policy details, Then the API shall return HTTP 404.
- **AC-4 (FR-3):** Given no policy ID in the retrieval request, When the request is submitted, Then the API shall return HTTP 400.
- **AC-5 (FR-5):** Given a successful retrieval, When the policy details response is inspected, Then it shall include policy ID, customer ID, policy type, coverage amount, premium amount, policy status, start date, and expiry date.
- **AC-6 (FR-6):** Given a valid policy ID, When policy details are returned, Then every returned policy field shall belong to the policy identified by that ID.
- **AC-7 (FR-7):** Given an existing policy ID and no caller authentication, When policy details are requested, Then the API shall permit the retrieval without checking the caller's identity or policy ownership.

## Business Rules

- **BR-1:** A missing policy ID shall produce HTTP 400.
- **BR-2:** A malformed policy ID or an ID with no matching policy shall produce HTTP 404.
- **BR-3:** A valid existing policy ID shall produce HTTP 200.
- **BR-4:** Possession of the policy ID shall be sufficient for retrieval; caller authentication and customer-ID matching shall not be required.

## Q&A Log

| Question | Answer |
|---|---|
| Is access limited to an authenticated customer retrieving their own policy? | No. Access is unauthenticated and policy ID alone is sufficient; no customer-ownership check is required. |
| What is the exact HTTP endpoint contract? | `Not Found` |
| What policy ID syntax applies? | `Not Found`; malformed and unmatched IDs both return 404. |
| What types and formats apply to response fields? | `Not Found` |
| What authoritative system supplies policy data? | `Not Found` |
| What performance, availability, reliability, and capacity targets apply? | `Not Found` |
| What error response bodies apply? | `Not Found`; preserve status-code requirements only. |

## Assumptions

- The policy ID is supplied as part of a retrieval request, but the request parameter name and representation are `Not Found`.
- The Jira invalid-ID requirement encompasses malformed IDs and IDs with no matching policy.
- HTTP 400 and 404 responses do not require a response body unless a later approved contract specifies one.
- No additional functional requirements are assumed beyond the Jira story and confirmed clarifications.

## Open Questions

- **OQ-1:** What is the exact HTTP method, path, request parameter name, and success/error response schema?
- **OQ-2:** What syntax, format, or validation rule defines a valid policy ID?
- **OQ-3:** What data types and formats are required for customer ID, policy type, coverage amount, premium amount, policy status, start date, and expiry date?
- **OQ-4:** What authoritative system or service supplies policy data, and what field mappings apply?
- **OQ-5:** What measurable performance, availability, reliability, and capacity targets apply?
- **OQ-6:** What response bodies, if any, are required for HTTP 400, HTTP 404, and other failure statuses?
