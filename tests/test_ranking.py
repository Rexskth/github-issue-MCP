from datetime import UTC, datetime

from github_issue_agent.models import Issue
from github_issue_agent.ranking import classify_issue, rank_issues


def make_issue(title: str, body: str, labels: list[str] | None = None) -> Issue:
    now = datetime.now(UTC)
    return Issue(
        title=title,
        description=body,
        labels=labels or ["good first issue"],
        repo="example/project",
        repo_url="https://github.com/example/project",
        repo_stars=500,
        url="https://github.com/example/project/issues/1",
        created_at=now,
        updated_at=now,
    )


def test_classifies_frontend_issue() -> None:
    issue = make_issue("Improve React button styling", "The CSS layout needs cleanup.")
    assert classify_issue(issue) == "frontend"


def test_classifies_backend_issue() -> None:
    issue = make_issue("Add API auth check", "Server endpoint should validate tokens.")
    assert classify_issue(issue) == "backend"


def test_frontend_priority_ranks_frontend_first() -> None:
    frontend = make_issue("Fix UI layout", "Clear task with expected styling behavior.")
    backend = make_issue("Improve database query", "Clear task with expected query behavior.")

    ranked = rank_issues([backend, frontend], priority="frontend")

    assert ranked[0].category == "frontend"
