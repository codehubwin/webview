"""Usage metering model.

Records billable / quota-relevant actions (image jobs, AI calls, etc.) so that
free-tier limits and, later, subscription entitlements can be enforced. Keeping
this as an append-only event log keeps quota logic flexible.
"""
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin

USAGE_CATEGORIES = ("ai_request", "resume_export")


class UsageRecord(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    __tablename__ = "usage_records"

    user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )

    category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    # Generic counter (e.g. tokens used, files processed).
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    user: Mapped["User | None"] = relationship(back_populates="usage_records")
