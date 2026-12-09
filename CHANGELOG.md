# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Added `repodoc`, a deterministic GitHub repository documentation snapshot CLI for generating `REPO_SNAPSHOT.md` with repository metadata, README guidance, health checks, releases, dependencies, activity, and warnings.
- Added bounded, read-only GitHub REST collection with required exit codes, optional endpoint handling, README redaction, sensitive-file counting, direct dependency parsing, and request-budget enforcement.
- Added mocked unit and integration coverage for CLI behavior, GitHub API failures, empty repositories, privacy, determinism, document rendering, and the 90% coverage gate.
- Added the documentation demo and deterministic checked-in sample report.

### Changed
- Changed repository snapshot output to use fixed section and list ordering, silently overwrite the selected file, and omit generation timestamps.
- Changed CLI validation to require a valid `OWNER/NAME` slug and reject non-positive `--max-deps` values before HTTP requests.

### Security
- Added bearer-token header-only handling and README credential redaction so `GITHUB_TOKEN` and recognized credential values are absent from report and process output.
- Added sensitive-looking filename counting without fetching or exposing file contents.
