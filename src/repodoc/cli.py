"""Command-line parsing and exit-status mapping for repodoc."""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from .activity import normalize_commits_with_warnings, normalize_release_with_warnings
from .client import GitHubClient
from .collector import SnapshotCollector
from .errors import NetworkError, OptionalDataError, RateLimitError, RepositoryUnavailableError
from .manifests import parse_dependencies
from .render import render_markdown
from .writer import write_markdown


EXIT_SUCCESS = 0
EXIT_WRITE = 1
EXIT_FATAL = 2
EXIT_RETRY = 3

_SLUG_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def validate_slug(slug: str) -> bool:
    """Return whether a repository slug has the required OWNER/NAME shape."""
    if not isinstance(slug, str) or not _SLUG_PATTERN.fullmatch(slug):
        return False
    owner, name = slug.split("/", 1)
    if not owner or not name or owner in {".", ".."} or name in {".", ".."}:
        return False
    if any(character.isspace() for character in slug) or "\\" in slug:
        return False
    if len(owner) > 39 or len(name) > 100:
        return False
    return True


def validate_repository_slug(slug: str) -> bool:
    """Compatibility name for repository-slug validation."""
    return validate_slug(slug)


def validate_max_deps(maximum: int) -> bool:
    """Return whether the dependency cap is a positive integer."""
    return isinstance(maximum, int) and not isinstance(maximum, bool) and maximum > 0


def validate_output_path(output: str | Path) -> bool:
    """Return whether an output value is a usable local path."""
    if not isinstance(output, (str, Path)):
        return False
    try:
        path = Path(output)
    except (TypeError, ValueError, OSError):
        return False
    return bool(str(path).strip()) and "\x00" not in str(path)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(prog="python -m repodoc")
    parser.add_argument("slug", help="Repository as OWNER/NAME")
    parser.add_argument("--output", default="REPO_SNAPSHOT.md", help="Markdown output path")
    parser.add_argument("--max-deps", type=int, default=20, help="Maximum dependencies")
    return parser


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    return build_parser().parse_args(argv)


def map_exit_status(outcome: str) -> int:
    """Map a CLI outcome name to its process exit status."""
    normalized = outcome.lower().replace("-", "_")
    if normalized in {"success", "optional", "empty"}:
        return EXIT_SUCCESS
    if normalized in {"validation", "fatal", "repository", "forbidden", "not_found"}:
        return EXIT_FATAL
    if normalized in {"network", "rate_limit", "retry"}:
        return EXIT_RETRY
    if normalized in {"write", "output", "io"}:
        return EXIT_WRITE
    return EXIT_FATAL


def run(argv: Sequence[str] | None = None) -> int:
    """Validate input, collect a bounded report, and write it locally."""
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        code = error.code if isinstance(error.code, int) else EXIT_FATAL
        return EXIT_FATAL if code != EXIT_SUCCESS else EXIT_SUCCESS

    if args.slug is None:
        return EXIT_SUCCESS
    if not validate_slug(args.slug):
        print("Invalid repository slug.", file=sys.stderr)
        return EXIT_FATAL
    if not validate_max_deps(args.max_deps):
        print("Invalid dependency limit.", file=sys.stderr)
        return EXIT_FATAL
    if not validate_output_path(args.output):
        print("Invalid output path.", file=sys.stderr)
        return EXIT_WRITE

    owner, repo = args.slug.split("/", 1)
    client = GitHubClient(token=os.environ.get("GITHUB_TOKEN"))
    collector = SnapshotCollector(client)

    try:
        snapshot = collector.collect(owner, repo)
    except (RepositoryUnavailableError, OptionalDataError):
        print("Repository is unavailable.", file=sys.stderr)
        return EXIT_FATAL
    except RateLimitError:
        print("GitHub rate limit reached. Retry later.", file=sys.stderr)
        return EXIT_RETRY
    except NetworkError:
        print("GitHub network request failed. Retry later.", file=sys.stderr)
        return EXIT_RETRY

    release_payload = getattr(snapshot, "release", None)
    normalized_release, release_warnings = normalize_release_with_warnings(release_payload)
    snapshot.release = normalized_release
    snapshot.warnings.extend(release_warnings)

    commits_payload = getattr(snapshot, "commits", [])
    normalized_commits, commit_warnings = normalize_commits_with_warnings(commits_payload)
    snapshot.commits = normalized_commits
    snapshot.warnings.extend(commit_warnings)

    requirements_text: str | None = None
    package_payload: object | None = None
    health = getattr(snapshot, "health", None)
    manifest_state = getattr(health, "dependency_manifest", "missing")

    if manifest_state == "present":
        try:
            requirements_text = client.get_requirements(owner, repo, snapshot.metadata.get("default_branch", ""))
        except OptionalDataError:
            requirements_text = None
            snapshot.warnings.append("requirements.txt is unavailable")

        try:
            package_payload = client.get_package_json(
                owner,
                repo,
                snapshot.metadata.get("default_branch_sha")
                or snapshot.metadata.get("default_branch", ""),
            )
        except OptionalDataError:
            package_payload = None
            snapshot.warnings.append("package.json is unavailable")

    dependencies, manifest_warnings = parse_dependencies(
        requirements_text,
        package_payload,
        args.max_deps,
    )
    snapshot.warnings.extend(manifest_warnings)

    markdown = render_markdown(snapshot, dependencies, args.max_deps)
    if not write_markdown(args.output, markdown):
        print("Unable to write the report.", file=sys.stderr)
        return EXIT_WRITE
    return EXIT_SUCCESS


def main(argv: Sequence[str] | None = None) -> int:
    """Entry-point wrapper for the CLI."""
    return run(argv)
