
from github import Auth, Github
from github.GithubException import GithubException

from backend.app.core.config import settings


class GitHubClient:
    """Handles authenticated communication with GitHub."""

    def __init__(self):
        if not settings.GITHUB_TOKEN:
            raise ValueError(
                "GitHub token is not configured. "
                "Please set GITHUB_TOKEN in your .env file."
            )

        auth = Auth.Token(settings.GITHUB_TOKEN)

        self.client = Github(
            auth=auth,
            timeout=15,
            per_page=100,
        )

    def verify_connection(self) -> dict:
        """Verify GitHub authentication and return account details."""

        try:
            user = self.client.get_user()

            return {
                "authenticated": True,
                "username": user.login,
                "name": user.name,
            }

        except GithubException as error:
            raise RuntimeError(
                f"GitHub authentication failed: {error.status}"
            ) from error
    
    def get_repository(self, full_name: str) -> dict:
        """Fetch repository metadata from GitHub."""

        try:
            repository = self.client.get_repo(full_name)

            return {
                "github_repo_id": repository.id,
                "name": repository.name,
                "full_name": repository.full_name,
                "owner": repository.owner.login,
                "description": repository.description,
                "default_branch": repository.default_branch,
                "is_private": repository.private,
                "stars": repository.stargazers_count,
                "forks": repository.forks_count,
                "created_at": repository.created_at,
                "updated_at": repository.updated_at,
            }

        except GithubException as error:
            raise RuntimeError(
                f"Failed to fetch repository: {error.status}"
            ) from error

    
    def get_repository_issues(
        self,
        full_name: str,
        state: str = "open",
    ) -> list[dict]:
        """Fetch repository issues from GitHub, excluding pull requests."""

        if state not in {"open", "closed", "all"}:
            raise ValueError(
                "Invalid issue state. Use 'open', 'closed', or 'all'."
            )

        try:
            repository = self.client.get_repo(full_name)

            github_issues = repository.get_issues(state=state)

            issues = []

            for issue in github_issues:

                # GitHub's Issues API also returns pull requests.
                if issue.pull_request is not None:
                    continue

                issues.append({
                    "github_issue_id": issue.id,
                    "issue_number": issue.number,
                    "title": issue.title,
                    "body": issue.body,
                    "state": issue.state,
                    "author": issue.user.login if issue.user else None,
                    "labels": [
                        {
                            "name": label.name,
                            "color": label.color,
                            "description": label.description,
                        }
                        for label in issue.labels
                    ],
                    "created_at": issue.created_at,
                    "updated_at": issue.updated_at,
                })

            return issues

        except GithubException as error:
            raise RuntimeError(
                f"Failed to fetch repository issues: {error.status}"
            ) from error

    
    def get_repository_labels(self, full_name: str) -> list[dict]:
        """Fetch all labels configured for a GitHub repository."""

        try:
            repository = self.client.get_repo(full_name)

            github_labels = repository.get_labels()

            labels = []

            for label in github_labels:
                labels.append({
                    "name": label.name,
                    "color": label.color,
                    "description": label.description,
                    "is_default": label.default,
                })

            return labels

        except GithubException as error:
            raise RuntimeError(
                f"Failed to fetch repository labels: {error.status}"
            ) from error


    def close(self) -> None:
        """Close the underlying GitHub client session."""

        self.client.close()
