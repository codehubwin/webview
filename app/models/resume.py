"""Resume domain models.

A ``Resume`` belongs to a ``User`` and is composed of ordered ``ResumeSection``
records. ``ResumeTemplate`` defines a reusable layout/style a resume can be
rendered with. Free-form section content is stored as JSON so the schema can
evolve without migrations for every new field.
"""
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.extensions import db
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin

SECTION_TYPES = (
    "summary",
    "experience",
    "education",
    "skills",
    "projects",
    "certifications",
    "custom",
)


class ResumeTemplate(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    __tablename__ = "resume_templates"

    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Layout configuration (fonts, colors, ordering) as JSON.
    config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_premium: Mapped[bool] = mapped_column(default=False, nullable=False)

    resumes: Mapped[list["Resume"]] = relationship(back_populates="template")


class Resume(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    __tablename__ = "resumes"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    template_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("resume_templates.id", ondelete="SET NULL"), nullable=True
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    # Top-level contact / header info as JSON (name, email, phone, links...).
    contact_info: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_public: Mapped[bool] = mapped_column(default=False, nullable=False)

    user: Mapped["User"] = relationship(back_populates="resumes")
    template: Mapped["ResumeTemplate | None"] = relationship(back_populates="resumes")
    sections: Mapped[list["ResumeSection"]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan",
        order_by="ResumeSection.position",
    )


class ResumeSection(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    __tablename__ = "resume_sections"

    resume_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True
    )

    section_type: Mapped[str] = mapped_column(String(32), nullable=False)
    heading: Mapped[str | None] = mapped_column(String(255), nullable=True)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Structured, section-specific payload (list of entries, bullet points...).
    content: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="sections")
