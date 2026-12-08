"""T-3 request-budget tests (FR-3, NFR-3, AC-10)."""

from __future__ import annotations

from unittest.mock import Mock, patch

import pytest

from repodoc.client import GitHubClient, RequestBudget
from repodoc.errors import OptionalDataError, RepositoryUnavailableError


def test_budget_starts_with_fixed_limits() -> None:
    """The request budget has separate five-API and two-content limits."""
    budget = RequestBudget()
    assert budget.api_limit == 5
    assert budget.content_limit == 2
    assert budget.api_calls == 0
    assert budget.content_fetches == 0


def test_budget_rejects_api_calls_after_limit() -> None:
    """The sixth API call is refused before network use."""
    budget = RequestBudget()
    for _ in range(5):
        budget.consume_api()
    with pytest.raises(RepositoryUnavailableError):
        budget.consume_api()


def test_budget_rejects_content_fetch_after_limit() -> None:
    """The third content fetch is refused before network use."""
    budget = RequestBudget()
    for _ in range(2):
        budget.consume_content()
    with pytest.raises(OptionalDataError):
        budget.consume_content()


def test_manifest_and_readme_counts_are_categorized_separately() -> None:
    """README and requirements are content fetches; package.json is an API call."""
    client = GitHubClient()
    responses = [
        Mock(status_code=200, headers={}, text='{"content":"cmVwb3J0"}'),
        Mock(status_code=404, headers={}),
        Mock(status_code=200, headers={}),
    ]
    responses[0].json.return_value = {"content": "cmVwb3J0"}
    responses[2].json.return_value = {"name": "package.json"}
    with patch("repodoc.client.requests.get", side_effect=responses):
        client.get_readme("owner", "repo", "main")
        with pytest.raises(OptionalDataError):
            client.get_requirements("owner", "repo", "main")
        client.get_package_json("owner", "repo", "main")
    assert client.budget.content_fetches == 2
    assert client.budget.api_calls == 1


def test_at_least_each_limit_is_enforced_across_client() -> None:
    """The client exposes accounting and refuses calls at exhausted limits."""
    client = GitHubClient()
    for _ in range(5):
        client.budget.consume_api()
    with pytest.raises(RepositoryUnavailableError):
        client.get_release("owner", "repo")
