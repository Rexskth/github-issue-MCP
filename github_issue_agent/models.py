from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Repository:
    full_name: str
    html_url: str
    description: str
    stars: int
    pushed_at: datetime


@dataclass(frozen=True)
class Issue:
    title: str
    description: str
    labels: list[str]
    repo: str
    repo_url: str
    repo_stars: int
    url: str
    created_at: datetime
    updated_at: datetime
    category: str = "other"
    score: float = 0.0

    def to_mcp_result(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "repo": self.repo,
            "title": self.title,
            "url": self.url,
            "labels": self.labels,
            "created_date": self.created_at.date().isoformat(),
            "updated_date": self.updated_at.date().isoformat(),
            "score": round(self.score, 2),
            "description": self.description,
        }
