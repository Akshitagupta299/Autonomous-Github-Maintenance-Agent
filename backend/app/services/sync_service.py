
from typing import Any

from sqlalchemy.orm import Session

from backend.app.integrations.github.client import GitHubClient
from backend.app.services.repository_service import save_repository
from backend.app.services.issue_service import save_issues
from backend.app.services.label_service import save_repository_labels


def sync_repository(
    db: Session,
    github_client: GitHubClient,
    full_name: str,
) -> dict[str, Any]:
    """
    Synchronize GitHub repository metadata, open issues,
    and repository labels with the local database.
    """

    # Step 1: Fetch repository metadata
    github_repository = github_client.get_repository(full_name)

    # Step 2: Save or update repository
    repository = save_repository(db, github_repository)

    # Step 3: Fetch open issues
    github_issues = github_client.get_repository_issues(
        full_name=full_name,
        state="open",
    )

    # Step 4: Save or update issues
    saved_issues = save_issues(
        db=db,
        repository_id=repository.id,
        github_issues=github_issues,
    )

    # Step 5: Fetch repository labels
    github_labels = github_client.get_repository_labels(full_name)

    # Step 6: Save or update repository labels
    saved_labels = save_repository_labels(
        db=db,
        repository_id=repository.id,
        github_labels=github_labels,
    )

    # Step 7: Return synchronization summary
    return {
        "repository": repository.full_name,
        "repository_id": repository.id,
        "issues_synced": len(saved_issues),
        "labels_synced": len(saved_labels),
        "status": "success",
    }
