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
