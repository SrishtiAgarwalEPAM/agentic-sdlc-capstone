"""Bounded, read-only GitHub REST client."""

from __future__ import annotations

import base64
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import quote

import requests

from .errors import (
    NetworkError,
    OptionalDataError,
    PayloadError,
    RateLimitError,
    RepositoryUnavailableError,
)


class RequestBudget:
    """Separate category counters for the fixed GitHub request plan."""

    api_limit = 5
    content_limit = 2

    def __init__(self) -> None:
        self.api_calls = 0
        self.content_fetches = 0

    def consume_api(self) -> None:
        """Reserve one API call, rejecting use beyond the fixed limit."""
        if self.api_calls >= self.api_limit:
            raise RepositoryUnavailableError("GitHub API request limit reached")
        self.api_calls += 1

    def consume_content(self) -> None:
        """Reserve one content fetch, rejecting use beyond the fixed limit."""
        if self.content_fetches >= self.content_limit:
            raise OptionalDataError("GitHub content request limit reached")
        self.content_fetches += 1


class GitHubClient:
    """Small REST client with fixed category accounting and no retries."""

    _slug_part = re.compile(r"^[A-Za-z0-9_.-]+$")

    def __init__(
        self,
        token: str | None = None,
        session: Any | None = None,
        timeout: float | tuple[float, float] = 10.0,
    ) -> None:
        self.token = token
        self.session = session or requests
        self.timeout = timeout
        self.budget = RequestBudget()

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if isinstance(self.token, str) and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    @staticmethod
    def _validate_part(owner: str, repo: str) -> None:
        if (
            not isinstance(owner, str)
            or not isinstance(repo, str)
            or not GitHubClient._slug_part.fullmatch(owner)
            or not GitHubClient._slug_part.fullmatch(repo)
            or owner in {".", ".."}
            or repo in {".", ".."}
        ):
            raise RepositoryUnavailableError("Invalid repository name")

    def _get(
        self,
        url: str,
        category: str,
        optional: bool = False,
        metadata: bool = False,
    ) -> requests.Response:
        if category == "content":
            self.budget.consume_content()
        else:
            self.budget.consume_api()

        try:
            response = self.session.get(url, headers=self._headers(), timeout=self.timeout)
        except (requests.Timeout, requests.ConnectionError) as error:
            raise NetworkError("GitHub network request failed") from error
        except requests.RequestException as error:
            raise NetworkError("GitHub network request failed") from error

        status = getattr(response, "status_code", 0)
        headers = getattr(response, "headers", {}) or {}
        if not isinstance(headers, Mapping):
            headers = {}

        if status in {408, 500, 502, 503, 504}:
            raise NetworkError("GitHub network request failed")

        if status == 429 or (
            status == 403
            and str(headers.get("X-RateLimit-Remaining", "")) == "0"
        ):
            raise RateLimitError(
                retry_after=headers.get("Retry-After"),
                reset=headers.get("X-RateLimit-Reset"),
            )

        if status == 404:
            if optional:
                raise OptionalDataError("GitHub optional data was not found")
            raise RepositoryUnavailableError("GitHub repository was not found")

        if status in {401, 403}:
            if optional:
                raise OptionalDataError("GitHub optional data was inaccessible")
            raise RepositoryUnavailableError("GitHub repository is inaccessible")

        if status < 200 or status >= 300:
            if optional:
                raise OptionalDataError("GitHub optional data was unavailable")
            raise RepositoryUnavailableError("GitHub repository request failed")

        return response

    def _json(
        self,
        url: str,
        category: str = "api",
        optional: bool = False,
        metadata: bool = False,
    ) -> Any:
        response = self._get(url, category, optional=optional, metadata=metadata)
        try:
            return response.json()
        except (ValueError, requests.exceptions.JSONDecodeError) as error:
            if optional:
                raise OptionalDataError("GitHub returned invalid JSON") from error
            raise RepositoryUnavailableError("GitHub repository returned invalid JSON") from error

    def get_repository(self, owner: str, repo: str) -> dict[str, Any]:
        self._validate_part(owner, repo)
        payload = self._json(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}",
            metadata=True,
        )
        if not isinstance(payload, dict):
            raise RepositoryUnavailableError("GitHub repository metadata is invalid")
        return payload

    def get_inventory(self, owner: str, repo: str, branch_sha: str) -> dict[str, Any]:
        self._validate_part(owner, repo)
        if not isinstance(branch_sha, str) or not branch_sha:
            raise OptionalDataError("Default branch SHA is unavailable")
        payload = self._json(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
            f"/git/trees/{quote(branch_sha, safe='')}?recursive=1",
            optional=True,
        )
        if not isinstance(payload, dict):
            raise OptionalDataError("GitHub inventory payload is invalid")
        return payload

    def get_release(self, owner: str, repo: str) -> dict[str, Any]:
        self._validate_part(owner, repo)
        payload = self._json(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/releases/latest",
            optional=True,
        )
        if not isinstance(payload, dict):
            raise OptionalDataError("GitHub release payload is invalid")
        return payload

    def get_commits(self, owner: str, repo: str) -> list[dict[str, Any]]:
        self._validate_part(owner, repo)
        payload = self._json(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/commits?per_page=5",
            optional=True,
        )
        if not isinstance(payload, list):
            raise OptionalDataError("GitHub commit payload is invalid")
        return [item for item in payload if isinstance(item, dict)]

    def get_package_json(self, owner: str, repo: str, ref: str) -> dict[str, Any]:
        self._validate_part(owner, repo)
        payload = self._json(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
            f"/contents/package.json?ref={quote(ref, safe='')}",
            optional=True,
        )
        if not isinstance(payload, dict):
            raise OptionalDataError("GitHub package manifest payload is invalid")
        return payload

    def get_readme(self, owner: str, repo: str, ref: str) -> str:
        return self._get_content(owner, repo, "readme", ref)

    def get_requirements(self, owner: str, repo: str, ref: str) -> str:
        return self._get_content(owner, repo, "requirements.txt", ref)

    def _get_content(self, owner: str, repo: str, name: str, ref: str) -> str:
        self._validate_part(owner, repo)
        if not isinstance(ref, str) or not ref:
            raise OptionalDataError("GitHub content reference is unavailable")
        response = self._get(
            f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
            f"/{name}?ref={quote(ref, safe='')}"
            if name == "readme"
            else f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
            f"/contents/requirements.txt?ref={quote(ref, safe='')}",
            category="content",
            optional=True,
        )
        try:
            payload = response.json()
        except (ValueError, requests.exceptions.JSONDecodeError) as error:
            raise OptionalDataError("GitHub returned invalid content JSON") from error
        if not isinstance(payload, dict):
            raise OptionalDataError("GitHub content payload is invalid")
        content = payload.get("content")
        encoding = payload.get("encoding")
        if not isinstance(content, str):
            raise OptionalDataError("GitHub content text is unavailable")
        if encoding == "base64" or isinstance(payload.get("encoding"), str):
            try:
                content = base64.b64decode(content).decode("utf-8")
            except (ValueError, UnicodeDecodeError):
                raise OptionalDataError("GitHub content text is invalid")
        elif not isinstance(content, str):
            raise OptionalDataError("GitHub content text is invalid")
        return content
