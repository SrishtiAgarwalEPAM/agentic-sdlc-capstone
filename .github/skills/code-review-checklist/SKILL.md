---
name: code-review-checklist
description: The 7-area review checklist (correctness, security, error handling, test coverage, clarity, DRY, dependency safety) with concrete checks. Use when reviewing code before a PR.
---
# Code review checklist

| Area | Review question | How to check |
|------|-----------------|--------------|
| Correctness | Does each component behave as specified in requirements.md? | Map each AC to code + a passing test |
| Security | Are secrets excluded from output? Is user input validated? | grep for secret patterns; read every input boundary; confirm output passes `redact()` |
| Error Handling | Are all API failures, missing files, empty repos handled gracefully? | List each failure mode; find handler + test; check exit codes |
| Test Coverage | Happy path AND `Not Found` / missing-field edge cases covered? | `pytest --cov`; list untested branches |
| Code Clarity | Names self-explanatory? Logic easy to follow without comments? | Read top-down; flag functions > 30 lines |
| DRY | Duplicated logic worth a shared function? | Look for repeated patterns across modules |
| Dependency Safety | Any known-vulnerable package versions? | `pip list`, `pip-audit`; confirm no unplanned deps |

Severity: **Blocker** (wrong/insecure, must fix), **Major** (should fix before merge), **Minor**, **Nit**. Every finding needs `file:line` evidence and a suggested fix.
