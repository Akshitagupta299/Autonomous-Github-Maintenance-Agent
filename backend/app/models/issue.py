
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Issue(Base):
    __tablename__ = "issues"

    __table_args__ = (
        UniqueConstraint(
            "repository_id",
            "issue_number",
            name="uq_repository_issue_number",
        ),
    )

    # Internal primary key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # GitHub identifiers
    github_issue_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True,
    )

    repository_id: Mapped[int] = mapped_column(
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    issue_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Issue information
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    state: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    author: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # GitHub labels stored as JSON
    labels: Mapped[list] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )

    # GitHub timestamps
    github_created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    github_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Local synchronization timestamp
    last_synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Used to detect issue changes before approved actions execute
    content_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    # Relationship with Repository
    repository: Mapped["Repository"] = relationship(
        back_populates="issues",
    )

    def __repr__(self) -> str:
        return (
            f"<Issue(id={self.id}, "
            f"issue_number={self.issue_number}, "
            f"title='{self.title}')>"
        )
