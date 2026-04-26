from __future__ import annotations

import asyncio
import os
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from github_issue_agent.models import Issue, Repository


class GitHubError(RuntimeError):
    """Raised when GitHub cannot fulfill the request."""


class GitHubClient:
    def __init__(self) -> None:
        token = os.getenv("GITHUB_TOKEN")
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "github-issue-agent-mcp",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"

        self._client = httpx.AsyncClient(
            base_url="https://api.github.com",
            headers=headers,
            timeout=httpx.Timeout(20.0),
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def search_repositories(
        self,
        topic: str,
        min_stars: int,
        active_within_days: int,
        limit: int,
    ) -> list[Repository]:
        pushed_after = (datetime.now(UTC) - timedelta(days=active_within_days)).date()
        query = f"topic:{topic.strip()} stars:>={min_stars} pushed:>={pushed_after}"
        data = await self._get(
            "/search/repositories",
            params={
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": max(1, min(limit, 50)),
            },
        )

        repos: list[Repository] = []
        for item in data.get("items", []):
            repos.append(
                Repository(
                    full_name=item["full_name"],
                    html_url=item["html_url"],
                    description=item.get("description") or "",
                    stars=item.get("stargazers_count") or 0,
                    pushed_at=_parse_github_datetime(item["pushed_at"]),
                )
            )
        return repos

    async def fetch_good_first_issues(self, repos: list[Repository]) -> list[Issue]:
        issue_batches = await asyncio.gather(
            *(self._fetch_repo_good_first_issues(repo) for repo in repos)
        )
        return [issue for batch in issue_batches for issue in batch]

    async def _fetch_repo_good_first_issues(self, repo: Repository) -> list[Issue]:
        data = await self._get(
            f"/repos/{repo.full_name}/issues",
            params={
                "state": "open",
                "labels": "good first issue",
                "sort": "updated",
                "direction": "desc",
                "per_page": 10,
            },
        )

        issues: list[Issue] = []
        for item in data:
            if "pull_request" in item:
                continue
            issues.append(
                Issue(
                    title=item["title"],
                    description=_clean_description(item.get("body") or ""),
                    labels=[label["name"] for label in item.get("labels", [])],
                    repo=repo.full_name,
                    repo_url=repo.html_url,
                    repo_stars=repo.stars,
                    url=item["html_url"],
                    created_at=_parse_github_datetime(item["created_at"]),
                    updated_at=_parse_github_datetime(item["updated_at"]),
                )
            )
        return issues

    async def _get(self, path: str, params: dict[str, Any]) -> Any:
        response = await self._client.get(path, params=params)
        if response.status_code == 403:
            message = response.json().get("message", "GitHub rate limit or access denied.")
            raise GitHubError(message)
        if response.status_code >= 400:
            raise GitHubError(f"GitHub API error {response.status_code}: {response.text}")
        return response.json()


def _parse_github_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _clean_description(body: str) -> str:
    body = " ".join(body.split())
    if len(body) <= 500:
        return body
    return body[:497].rstrip() + "..."
