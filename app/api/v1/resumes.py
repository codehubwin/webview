"""Resume CRUD endpoints (auth required).

Provides resume create/list/read/update/delete plus nested section management.
AI-assisted generation is intentionally NOT implemented here yet — only the data
models and storage are provided.
"""
from __future__ import annotations

from flask.views import MethodView
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_smorest import Blueprint, abort

from app.extensions import db
from app.models.resume import Resume, ResumeSection, ResumeTemplate
from app.schemas.resume import (
    ResumeSchema,
    ResumeSectionCreateSchema,
    ResumeSectionSchema,
    ResumeTemplateSchema,
    ResumeUpdateSchema,
)

blp = Blueprint(
    "resumes",
    "resumes",
    url_prefix="/api/v1/resumes",
    description="Resume builder data models and storage",
)


def _get_owned_resume(resume_id: str) -> Resume:
    resume = db.session.get(Resume, resume_id)
    if resume is None or resume.user_id != get_jwt_identity():
        abort(404, message="Resume not found.")
    return resume


@blp.route("")
class ResumeCollection(MethodView):
    @jwt_required()
    @blp.response(200, ResumeSchema(many=True))
    def get(self):
        """List the authenticated user's resumes."""
        return (
            db.session.query(Resume)
            .filter_by(user_id=get_jwt_identity())
            .order_by(Resume.updated_at.desc())
            .all()
        )

    @jwt_required()
    @blp.arguments(ResumeSchema)
    @blp.response(201, ResumeSchema)
    def post(self, payload):
        """Create a new resume."""
        resume = Resume(
            user_id=get_jwt_identity(),
            title=payload["title"],
            template_id=payload.get("template_id"),
            contact_info=payload.get("contact_info", {}),
            is_public=payload.get("is_public", False),
        )
        db.session.add(resume)
        db.session.commit()
        return resume


@blp.route("/<string:resume_id>")
class ResumeItem(MethodView):
    @jwt_required()
    @blp.response(200, ResumeSchema)
    def get(self, resume_id):
        """Fetch a single resume with its sections."""
        return _get_owned_resume(resume_id)

    @jwt_required()
    @blp.arguments(ResumeUpdateSchema)
    @blp.response(200, ResumeSchema)
    def patch(self, payload, resume_id):
        """Update resume metadata."""
        resume = _get_owned_resume(resume_id)
        for key, value in payload.items():
            setattr(resume, key, value)
        db.session.commit()
        return resume

    @jwt_required()
    @blp.response(204)
    def delete(self, resume_id):
        """Delete a resume and its sections."""
        resume = _get_owned_resume(resume_id)
        db.session.delete(resume)
        db.session.commit()
        return ""


@blp.route("/<string:resume_id>/sections")
class SectionCollection(MethodView):
    @jwt_required()
    @blp.arguments(ResumeSectionCreateSchema)
    @blp.response(201, ResumeSectionSchema)
    def post(self, payload, resume_id):
        """Add a section to a resume."""
        _get_owned_resume(resume_id)
        section = ResumeSection(resume_id=resume_id, **payload)
        db.session.add(section)
        db.session.commit()
        return section


@blp.route("/<string:resume_id>/sections/<string:section_id>")
class SectionItem(MethodView):
    @jwt_required()
    @blp.arguments(ResumeSectionCreateSchema)
    @blp.response(200, ResumeSectionSchema)
    def put(self, payload, resume_id, section_id):
        """Replace a section's content."""
        _get_owned_resume(resume_id)
        section = db.session.get(ResumeSection, section_id)
        if section is None or section.resume_id != resume_id:
            abort(404, message="Section not found.")
        for key, value in payload.items():
            setattr(section, key, value)
        db.session.commit()
        return section

    @jwt_required()
    @blp.response(204)
    def delete(self, resume_id, section_id):
        """Delete a section."""
        _get_owned_resume(resume_id)
        section = db.session.get(ResumeSection, section_id)
        if section is None or section.resume_id != resume_id:
            abort(404, message="Section not found.")
        db.session.delete(section)
        db.session.commit()
        return ""


@blp.route("/templates")
class TemplateCollection(MethodView):
    @jwt_required(optional=True)
    @blp.response(200, ResumeTemplateSchema(many=True))
    def get(self):
        """List available resume templates."""
        return db.session.query(ResumeTemplate).order_by(ResumeTemplate.name).all()
