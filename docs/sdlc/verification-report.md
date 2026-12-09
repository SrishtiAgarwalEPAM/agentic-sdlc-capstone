# Stage 7 Verification Report — EPMCDMETST-77213

Status: Approved

## Verification environment

- Repository root: `C:\Users\SrishtiAgarwal1\Documents\Project\agentic-sdlc-capstone`
- Python: `3.15.2-final-0`
- Platform: `win32`
- pytest: `8.4.1`
- pytest-cov: `6.2.1`

## 1. Unit and integration tests with coverage

Command:

```text
python -m pytest -v --cov=repodoc --cov-report=term-missing --cov-fail-under=90
```

Actual output:

```text
Name                       Stmts   Miss  Cover   Missing
src\repodoc\__init__.py        1      0   100%
src\repodoc\__main__.py        3      0   100%
src\repodoc\activity.py      103     16    84%   27, 54, 81-86, 102, 108-109, 112-113, 129-130, 141
src\repodoc\cli.py           125      8    94%   37, 59-60, 102, 110-111, 171-172
src\repodoc\client.py        136     11    92%   98-99, 125, 129-131, 157, 190, 213, 228, 239
src\repodoc\collector.py      91      8    91%   48, 102, 126, 165-166, 175, 188-189
src\repodoc\errors.py         11      0   100%
src\repodoc\manifests.py      94     14    85%   29, 33, 36, 56, 70-77, 95, 119, 142, 151
src\repodoc\models.py         24      0   100%
src\repodoc\privacy.py        25      0   100%
src\repodoc\render.py         98      4    96%   23, 29, 44, 81
src\repodoc\writer.py         15      0   100%
TOTAL                        726     61    92%
Required test coverage of 90% reached. Total coverage: 91.60%
============================= 164 passed in 1.92s =============================
```

Exit code: `0`

**Status: PASS** — all 164 tests passed and coverage is 91.60%, exceeding the 90% gate.

## 2. Acceptance-criteria traceability

| AC | Passing test(s) | Result |
|---|---|---|
| AC-1 | `test_supported_invocation_parses_output`, `test_valid_invocation_reaches_success_boundary`, `test_run_writes_full_report_and_is_silent` | PASS |
| AC-2 | `test_write_overwrites_bytes_identically` | PASS |
| AC-3 | `test_malformed_slug_returns_fatal_without_request`, `test_no_arguments_is_invalid_and_makes_no_request`, `test_malformed_slug_is_rejected_without_http` | PASS |
| AC-4 | `test_both_manifests_are_parsed_and_sorted`, `test_fixed_section_order_and_no_timestamp`, `test_commits_sorted_by_valid_date_author_message_and_sha` | PASS |
| AC-5 | `test_readme_credential_labels_are_redacted_for_all_separators`, `test_readme_excerpt_uses_first_nonempty_paragraph_and_normalizes_whitespace`, `test_readme_excerpt_redacts_before_applying_300_character_cap` | PASS |
| AC-6 | `test_bearer_token_is_header_only_and_never_returned` | PASS |
| AC-7 | `test_health_contract_present_missing_and_not_found_states`, `test_health_contract_handles_malformed_inventory_as_not_found` | PASS |
| AC-8 | `test_parse_args_uses_default_max_deps`, `test_invalid_limit_returns_fatal_without_request`, `test_requirements_are_sorted_deduplicated_and_capped`, `test_package_json_runtime_dependencies_exclude_dev_dependencies` | PASS |
| AC-9 | `test_sensitive_inventory_names_are_counted_without_returning_names`, `test_sensitive_inventory_matching_is_case_insensitive_and_counts_nested_paths` | PASS |
| AC-10 | `test_at_least_each_limit_is_enforced_across_client`, `test_manifest_and_readme_counts_are_categorized_separately`, `test_neither_manifest_is_not_fetched` | PASS |
| AC-11 | `test_repository_404_is_fatal_without_retry`, `test_private_repository_is_fatal`, `test_private_or_missing_repository_is_fatal` | PASS |
| AC-12 | `test_run_maps_rate_limit_to_retry_status`, `test_run_maps_network_failure_to_retry_status`, `test_network_failure_is_retry_status`, `test_network_failure_is_retry_class_and_has_no_retry` | PASS |
| AC-13 | `test_empty_repository_succeeds_with_not_found`, `test_empty_size_repository_skips_inventory_and_uses_not_found_health`, `test_empty_and_missing_values_are_not_found` | PASS |
| AC-14 | `test_optional_manifest_failure_is_warning`, `test_unavailable_release_emits_one_warning`, `test_collector_optional_failures_remain_success_data` | PASS |
| AC-15 | `test_fixed_section_order_and_no_timestamp`, `test_write_overwrites_bytes_identically`, `test_commits_sorted_by_valid_date_author_message_and_sha`, `test_documentation_sample_matches_deterministic_report_format` | PASS |
| AC-16 | `test_coverage_gate_requires_at_least_90_percent`, `test_package_import_succeeds`, and the complete mocked-network suite | PASS |
| AC-17 | `test_pinned_dependency_manifests_match_the_approved_additions`, `test_coverage_gate_requires_at_least_90_percent` | PASS |

**Status: PASS** — every `AC-n` has at least one passing test.

## 3. End-to-end demo and exit codes

The PowerShell session did not have `sh` on `PATH`; the exact POSIX script was run with Git for Windows Bash:

```text
& 'C:\Program Files\Git\bin\bash.exe' examples/demo.sh
```

Actual output for success, run twice:

```text
Demo passed: generated report matches the checked-in sample.
```

Exit code: `0`

Temporary-copy drift check:

```text
Demo drift: generated report differs from the checked-in sample.
Exit code: 1
```

Temporary-copy error check with the sample removed:

```text
Demo error: sample report is missing.
Exit code: 2
```

**Status: PASS** — success `0`, drift `1`, and error `2` branches were confirmed.

## 4. Document quality check

Target: `examples/sample_output_DOCUMENTATION.md`

Required sections found:

- `# Repository Snapshot`
- `## Repository Overview`
- `## README`
- `## Health Checklist`
- `## Latest Release`
- `## Direct Dependencies`
- `## Recent Activity`
- `## Warnings`

Missing/unavailable facts use `Not Found`:

- License: `Not Found`
- CI: `Not Found`
- Tests: `Not Found`
- Latest Release: `Not Found`
- Recent Activity: `Not Found`

No heading is empty.

Secret scan command pattern:

```text
REALSECRET|realpass|ghp_|AKIA|BEGIN .*PRIVATE
```

Actual result:

```text
No matches found
```

Determinism actual output:

```text
Determinism passed: two generations equal the checked-in sample.
```

The `test_documentation_sample_matches_deterministic_report_format` test also passed in the 164-test suite.

**Status: PASS**

## 5. Dependency check

`requirements.txt`:

```text
requests==2.33.0
```

Runtime audit command:

```text
python -m pip_audit -r requirements.txt
```

Actual output:

```text
No known vulnerabilities found
```

Exit code: `0`

`requirements-dev.txt`:

```text
pytest==9.0.3
pytest-cov==6.2.1
pip-audit==2.9.0
```

Development audit command:

```text
python -m pip_audit -r requirements-dev.txt
```

Actual output:

```text
No known vulnerabilities found
```

Exit code: `0`

The repository's runtime dependency set is therefore **not zero**: it contains the story-specific pinned `requests==2.33.0` exception required by FR-17 and NFR-8. There are no other runtime dependencies in the manifest. Both runtime and development audit sets pass.

**Status: PASS**

## Final verdict

| Check | Status |
|---|---|
| Unit/integration tests and 90% coverage | PASS |
| Traceability for every `AC-n` | PASS |
| End-to-end demo exit codes `0`/`1`/`2` | PASS |
| Document quality and secret scan | PASS |
| Determinism: generate twice and compare | PASS |
| Runtime dependency audit | PASS |
| Development dependency audit | PASS |
| Stage 7 gate | PASSED |

**Overall verdict: PASS**
