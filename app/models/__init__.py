"""SQLAlchemy models.

Importing every model here ensures they are registered on the metadata before
Flask-Migrate autogenerates migrations.
"""
from app.models.resume import Resume, ResumeSection, ResumeTemplate
from app.models.usage import UsageRecord
from app.models.user import User

__all__ = [
    "User",
    "Resume",
    "ResumeSection",
    "ResumeTemplate",
    "UsageRecord",
]
