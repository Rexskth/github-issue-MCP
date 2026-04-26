from __future__ import annotations

import math
from dataclasses import replace
from datetime import UTC, datetime

from github_issue_agent.models import Issue

FRONTEND_KEYWORDS = {
    "ui",
    "ux",
    "frontend",
    "front-end",
    "css",
    "html",
    "react",
    "vue",
    "angular",
    "svelte",
    "design",
    "styling",
    "layout",
    "component",
    "accessibility",
    "a11y",
}

BACKEND_KEYWORDS = {
    "api",
    "backend",
    "back-end",
    "database",
    "db",
    "server",
    "auth",
    "authentication",
    "authorization",
    "performance",
    "cache",
    "endpoint",
    "migration",
    "sql",
}

CATEGORY_WEIGHTS = {
    "frontend": {"frontend": 100.0, "backend": 60.0, "other": 20.0},
    "backend": {"backend": 100.0, "frontend": 60.0, "other": 20.0},
    "other": {"other": 100.0, "frontend": 50.0, "backend": 50.0},
    "balanced": {"frontend": 80.0, "backend": 75.0, "other": 45.0},
}


def rank_issues(issues: list[Issue], priority: str = "frontend") -> list[Issue]:
    weights = CATEGORY_WEIGHTS.get(priority, CATEGORY_WEIGHTS["frontend"])
    ranked = []
    for issue in issues:
        category = classify_issue(issue)
        score = (
            weights[category]
            + _recency_score(issue.updated_at)
            + _clarity_score(issue.description)
            + _repo_score(issue.repo_stars)
        )
        ranked.append(replace(issue, category=category, score=score))

    return sorted(ranked, key=lambda item: item.score, reverse=True)


def classify_issue(issue: Issue) -> str:
    text = " ".join([issue.title, issue.description, " ".join(issue.labels)]).lower()
    frontend_hits = sum(1 for keyword in FRONTEND_KEYWORDS if keyword in text)
    backend_hits = sum(1 for keyword in BACKEND_KEYWORDS if keyword in text)

    if frontend_hits > backend_hits and frontend_hits > 0:
        return "frontend"
    if backend_hits > 0:
        return "backend"
    return "other"


def _recency_score(updated_at: datetime) -> float:
    age_days = max(0, (datetime.now(UTC) - updated_at).days)
    return max(0.0, 30.0 - min(age_days, 180) / 6)


def _clarity_score(description: str) -> float:
    length = len(description.strip())
    if length == 0:
        return 0.0

    score = 5.0
    if length >= 250:
        score += 10.0
    elif length >= 80:
        score += 6.0

    lower = description.lower()
    clarity_markers = ["steps", "expected", "actual", "screenshot", "reproduce", "task"]
    score += min(10.0, sum(2.0 for marker in clarity_markers if marker in lower))
    return score


def _repo_score(stars: int) -> float:
    if stars <= 0:
        return 0.0
    return min(15.0, math.log10(stars + 1) * 4)
