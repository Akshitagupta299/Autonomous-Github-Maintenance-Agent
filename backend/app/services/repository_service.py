from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.repository import Repository

def save_repository(
    db: Session,
    github_data: dict[str, Any],
) -> Repository:
    """Save a GitHub repository or update its existing record."""

    try:
        # Find the repository
        repository = db.scalar(
            select(Repository).where(
                Repository.github_repo_id == github_data["github_repo_id"]
            )
        )

        repository_data = {
            "owner": github_data["owner"],
            "name": github_data["name"],
            "full_name": github_data["full_name"],
            "description": github_data["description"],
            "default_branch": github_data["default_branch"],
            "is_private": github_data["is_private"],
            "github_created_at": github_data["created_at"],
            "github_updated_at": github_data["updated_at"],
            "last_synced_at": datetime.now(timezone.utc),
        }

        if repository is None:
            repository = Repository(
                github_repo_id=github_data["github_repo_id"],
                **repository_data,
            )

            db.add(repository)

        else:
            for key, value in repository_data.items():
                setattr(repository, key, value)

        db.commit()
        db.refresh(repository)

        return repository

    except Exception:
        db.rollback()
        raise