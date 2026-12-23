import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.issue import Issue


def generate_issue_content_hash(github_issue: dict[str, Any]) -> str:
    """Generate a stable hash from the meaningful issue content."""

    labels = sorted(
        github_issue.get("labels", []),
        key=lambda label: label["name"],
    )

    content = {
        "title": github_issue["title"],
        "body": github_issue.get("body"),
        "state": github_issue["state"],
        "labels": labels,
    }

    serialized_content = json.dumps(
        content,
        sort_keys=True,
        ensure_ascii=False,
    )

    return hashlib.sha256(
        serialized_content.encode("utf-8")
    ).hexdigest()


def save_issues(
    db: Session,
    repository_id: int,
    github_issues: list[dict[str, Any]],
) -> list[Issue]:
    """Save new GitHub issues or update existing issue records."""

    saved_issues = []

    try:
        for github_issue in github_issues:

            issue = db.scalar(
                select(Issue).where(
                    Issue.github_issue_id
                    == github_issue["github_issue_id"]
                )
            )

            issue_data = {
                "repository_id": repository_id,
                "issue_number": github_issue["issue_number"],
                "title": github_issue["title"],
                "body": github_issue.get("body"),
                "state": github_issue["state"],
                "author": github_issue.get("author"),
                "labels": github_issue.get("labels", []),
                "github_created_at": github_issue.get("created_at"),
                "github_updated_at": github_issue.get("updated_at"),
                "last_synced_at": datetime.now(timezone.utc),
                "content_hash": generate_issue_content_hash(github_issue),
            }

            if issue is None:
                issue = Issue(
                    github_issue_id=github_issue["github_issue_id"],
                    **issue_data,
                )
                db.add(issue)

            else:
                if issue.repository_id != repository_id:
                    raise ValueError(
                        "GitHub issue belongs to a different repository."
                    )

                for key, value in issue_data.items():
                    setattr(issue, key, value)

            saved_issues.append(issue)

        db.commit()

        for issue in saved_issues:
            db.refresh(issue)

        return saved_issues

    except Exception:
        db.rollback()
        raise
