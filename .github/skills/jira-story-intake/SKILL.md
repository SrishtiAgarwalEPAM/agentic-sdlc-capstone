---
name: jira-story-intake
description: Fetch a Jira story and turn it into clarifying questions and testable requirements. Use when starting requirements work from a Jira issue, Confluence page or Word document.
---
# Jira story intake

## Fetching
1. Jira key -> use the Atlassian MCP tools: get issue (summary, description, acceptance criteria, labels, comments), then linked Confluence pages.
2. Confluence URL/Word file -> read the page/file. If unreachable, ask the human to paste the text.

## Ambiguity checklist (ask only what matters; propose a default for each)
- Inputs: what exactly is scanned, in what formats, how large?
- Outputs: file name, format, location, who consumes it?
- Missing data: what is written when a fact cannot be found? (this project: `Not Found`)
- Failure: invalid path, empty input, network/API failure, partial failure?
- Security: which data must never appear in output?
- Quality: determinism, performance, platform support, test expectations?
- Scope: what is explicitly out of scope?

## Question format
Numbered; each has a **Proposed default** so the human can answer "yes". Keep to <= 8.

## Acceptance criteria format
`AC-n (FR-x): Given <context> When <action> Then <observable result>` — each must be testable by an automated test.
