from __future__ import annotations

from typing import Any, Literal

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from github_issue_agent.github_client import GitHubClient, GitHubError
from github_issue_agent.ranking import rank_issues

load_dotenv()

mcp = FastMCP(
    "GitHub Issue Agent",
    instructions=(
        "Finds open-source GitHub issues labeled good first issue and ranks "
        "them by frontend, backend, or general contribution fit."
    ),
    json_response=True,
)


@mcp.tool()
async def search_issues(
    topic: str,
    priority: Literal["frontend", "backend", "other", "balanced"] = "frontend",
    min_stars: int = 100,
    max_repos: int = 8,
    max_issues: int = 20,
    active_within_days: int = 365,
) -> dict[str, Any]:
    """Search GitHub for open good-first-issues in repositories matching a topic.

    Args:
        topic: GitHub topic or domain, such as healthcare, fintech, ai, devtools, react.
        priority: Ranking preference. Use frontend for UI work, backend for server work,
            other for general issues, or balanced for all categories.
        min_stars: Minimum repository stars to include.
        max_repos: Maximum repositories to inspect.
        max_issues: Maximum ranked issues to return.
        active_within_days: Only include repositories pushed within this many days.
    """
    client = GitHubClient()
    try:
        repos = await client.search_repositories(
            topic=topic,
            min_stars=min_stars,
            active_within_days=active_within_days,
            limit=max_repos,
        )
        raw_issues = await client.fetch_good_first_issues(repos=repos)
    except GitHubError as exc:
        return {
            "error": str(exc),
            "hint": "Check GITHUB_TOKEN in your .env if you hit rate limits.",
            "results": [],
        }
    finally:
        await client.close()

    ranked = rank_issues(raw_issues, priority=priority)[:max_issues]
    return {
        "topic": topic,
        "priority": priority,
        "repository_count": len(repos),
        "issue_count": len(raw_issues),
        "results": [issue.to_mcp_result() for issue in ranked],
    }


@mcp.tool()
def explain_ranking() -> dict[str, Any]:
    """Explain how issues are classified and scored."""
    return {
        "categories": {
            "frontend": ["ui", "frontend", "css", "react", "design", "styling"],
            "backend": ["api", "database", "server", "auth", "performance"],
            "other": ["anything that does not strongly match frontend or backend"],
        },
        "ranking": [
            "Preferred category gets the largest boost.",
            "Recently updated issues rank higher.",
            "Issues with clearer descriptions rank higher.",
            "Repositories with more stars get a small trust boost.",
        ],
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
