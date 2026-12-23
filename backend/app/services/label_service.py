
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.repository_label import RepositoryLabel


def save_repository_labels(
    db: Session,
    repository_id: int,
    github_labels: list[dict[str, Any]],
) -> list[RepositoryLabel]:
    """Save new repository labels or update existing labels."""

    saved_labels = []

    try:
        for github_label in github_labels:

            label = db.scalar(
                select(RepositoryLabel).where(
                    RepositoryLabel.repository_id == repository_id,
                    RepositoryLabel.name == github_label["name"],
                )
            )

            label_data = {
                "color": github_label.get("color"),
                "description": github_label.get("description"),
                "is_default": github_label.get("is_default", False),
            }

            if label is None:
                label = RepositoryLabel(
                    repository_id=repository_id,
                    name=github_label["name"],
                    **label_data,
                )
                db.add(label)

            else:
                for key, value in label_data.items():
                    setattr(label, key, value)

            saved_labels.append(label)

        db.commit()

        for label in saved_labels:
            db.refresh(label)

        return saved_labels

    except Exception:
        db.rollback()
        raise
