"""T-3 bounded GitHub REST client tests (FR-3, FR-4, FR-14, FR-15)."""

from __future__ import annotations

from unittest.mock import Mock, patch

import pytest
import requests

from repodoc.client import GitHubClient
from repodoc.errors import NetworkError, OptionalDataError, RateLimitError, RepositoryUnavailableError


def test_repository_404_is_fatal_without_retry() -> None:
    """A repository metadata 404 is classified as a fatal repository failure."""
    response = Mock(status_code=404)
    with patch("repodoc.client.requests.get", return_value=response) as get:
        client = GitHubClient()
        with pytest.raises(RepositoryUnavailableError):
            client.get_repository("owner", "repo")
    get.assert_called_once()


def test_private_repository_is_fatal() -> None:
    """A private or inaccessible metadata response is fatal."""
    response = Mock(status_code=403, headers={})
    with patch("repodoc.client.requests.get", return_value=response):
        client = GitHubClient()
        with pytest.raises(RepositoryUnavailableError):
            client.get_repository("owner", "repo")


def test_rate_limit_status_is_not_optional() -> None:
    """Rate-limit responses use retry classification."""
    status = 429
    headers = {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "123"}
    response = Mock(status_code=status, headers=headers)
    with patch("repodoc.client.requests.get", return_value=response):
        client = GitHubClient()
        with pytest.raises(RateLimitError):
            client.get_repository("owner", "repo")


def test_network_failure_is_retry_class_and_has_no_retry() -> None:
    """A requests transport failure is classified and retried neither automatically nor explicitly."""
    with patch("repodoc.client.requests.get", side_effect=requests.ConnectionError("down")) as get:
        client = GitHubClient()
        with pytest.raises(NetworkError):
            client.get_repository("owner", "repo")
    get.assert_called_once()


def test_optional_404_is_not_repository_fatal() -> None:
    """Optional endpoints remain optional when they return 404."""
    response = Mock(status_code=404, headers={})
    with patch("repodoc.client.requests.get", return_value=response):
        client = GitHubClient()
        with pytest.raises(OptionalDataError):
            client.get_release("owner", "repo")


def test_bearer_token_is_header_only_and_never_returned() -> None:
    """The optional token is sent through Authorization and is absent from payload output."""
    response = Mock(status_code=200, headers={})
    response.json.return_value = {"name": "repo"}
    with patch("repodoc.client.requests.get", return_value=response) as get:
        client = GitHubClient(token="test-placeholder")
        payload = client.get_repository("owner", "repo")
    assert payload == {"name": "repo"}
    assert "test-placeholder" not in repr(payload)
    kwargs = get.call_args.kwargs
    assert kwargs["headers"]["Authorization"] == "Bearer test-placeholder"


def test_read_only_get_is_used() -> None:
    """Repository requests use a read-only GET method."""
    response = Mock(status_code=200, headers={})
    response.json.return_value = {}
    with patch("repodoc.client.requests.get", return_value=response) as get:
        GitHubClient().get_repository("owner", "repo")
    assert get.call_args.args
    assert "GET" not in repr(get.call_args.kwargs)


def test_inventory_release_commit_and_package_payloads_are_parsed() -> None:
    """Available optional payload methods return validated dictionaries and lists."""
    client = GitHubClient()
    responses = [
        Mock(status_code=200, headers={}),
        Mock(status_code=200, headers={}),
        Mock(status_code=200, headers={}),
        Mock(status_code=200, headers={}),
    ]
    responses[0].json.return_value = {"truncated": False, "tree": []}
    responses[1].json.return_value = {"tag_name": "v1"}
    responses[2].json.return_value = [{"sha": "abc"}]
    responses[3].json.return_value = {"content": "e30=", "encoding": "base64"}
    with patch("repodoc.client.requests.get", side_effect=responses):
        assert client.get_inventory("owner", "repo", "abc")["truncated"] is False
        assert client.get_release("owner", "repo")["tag_name"] == "v1"
        assert client.get_commits("owner", "repo")[0]["sha"] == "abc"
        assert client.get_package_json("owner", "repo", "main")["content"] == "e30="


def test_invalid_slug_and_inventory_reference_are_safe() -> None:
    """Invalid repository inputs do not reach network code."""
    client = GitHubClient()
    with pytest.raises(RepositoryUnavailableError):
        client.get_repository("../bad", "repo")
    with pytest.raises(OptionalDataError):
        client.get_inventory("owner", "repo", "")


@pytest.mark.parametrize("status", [401, 403])
def test_inaccessible_repository_status_is_fatal(status: int) -> None:
    """Authentication and forbidden metadata responses are fatal."""
    response = Mock(status_code=status, headers={})
    with patch("repodoc.client.requests.get", return_value=response):
        with pytest.raises(RepositoryUnavailableError):
            GitHubClient().get_repository("owner", "repo")


@pytest.mark.parametrize("status", [500, 502, 503, 504])
def test_http_network_failures_are_retry_class(status: int) -> None:
    """Retryable HTTP failures are not retried automatically."""
    response = Mock(status_code=status, headers={})
    with patch("repodoc.client.requests.get", return_value=response) as get:
        with pytest.raises(NetworkError):
            GitHubClient().get_repository("owner", "repo")
    get.assert_called_once()


def test_malformed_optional_json_is_not_fatal_to_repository_boundary() -> None:
    """Malformed optional payload JSON is an optional-data failure."""
    response = Mock(status_code=200, headers={})
    response.json.side_effect = ValueError("bad json")
    with patch("repodoc.client.requests.get", return_value=response):
        with pytest.raises(OptionalDataError):
            GitHubClient().get_release("owner", "repo")


def test_malformed_metadata_json_is_fatal() -> None:
    """Malformed repository metadata JSON is fatal."""
    response = Mock(status_code=200, headers={})
    response.json.side_effect = ValueError("bad json")
    with patch("repodoc.client.requests.get", return_value=response):
        with pytest.raises(RepositoryUnavailableError):
            GitHubClient().get_repository("owner", "repo")


def test_successful_readme_and_requirements_decode_base64() -> None:
    """Two content fetches decode REST content safely."""
    client = GitHubClient()
    readme = Mock(status_code=200, headers={})
    readme.json.return_value = {"content": "cmVhZG1l", "encoding": "base64"}
    requirements = Mock(status_code=200, headers={})
    requirements.json.return_value = {"content": "cmVxdWVzdHM=", "encoding": "base64"}
    with patch("repodoc.client.requests.get", side_effect=[readme, requirements]):
        assert client.get_readme("owner", "repo", "main") == "readme"
        assert client.get_requirements("owner", "repo", "main") == "requests"


def test_invalid_optional_payload_shapes_are_optional_failures() -> None:
    """Wrong JSON shapes for optional endpoints do not escape as crashes."""
    response = Mock(status_code=200, headers={})
    response.json.return_value = []
    with patch("repodoc.client.requests.get", return_value=response):
        client = GitHubClient()
        with pytest.raises(OptionalDataError):
            client.get_inventory("owner", "repo", "abc")
        with pytest.raises(OptionalDataError):
            client.get_release("owner", "repo")
        with pytest.raises(OptionalDataError):
            client.get_package_json("owner", "repo", "main")


def test_invalid_content_payload_shapes_are_optional_failures() -> None:
    """Missing or malformed content fields are safely classified as optional."""
    missing_text = Mock(status_code=200, headers={})
    missing_text.json.return_value = {"encoding": "base64"}
    invalid_text = Mock(status_code=200, headers={})
    invalid_text.json.return_value = {"content": "////", "encoding": "base64"}
    invalid_json = Mock(status_code=200, headers={})
    invalid_json.json.side_effect = ValueError("bad json")

    with patch("repodoc.client.requests.get", return_value=missing_text):
        with pytest.raises(OptionalDataError):
            GitHubClient().get_readme("owner", "repo", "main")
    with patch("repodoc.client.requests.get", return_value=invalid_text):
        with pytest.raises(OptionalDataError):
            GitHubClient().get_requirements("owner", "repo", "main")
    with patch("repodoc.client.requests.get", return_value=invalid_json):
        with pytest.raises(OptionalDataError):
            GitHubClient().get_readme("owner", "repo", "main")
