"""Resume domain schemas."""
from __future__ import annotations

from marshmallow import Schema, fields, validate

from app.models.resume import SECTION_TYPES


class ResumeSectionSchema(Schema):
    id = fields.String(dump_only=True)
    section_type = fields.String(
        required=True, validate=validate.OneOf(SECTION_TYPES)
    )
    heading = fields.String(required=False, allow_none=True)
    position = fields.Integer(required=False, load_default=0)
    content = fields.Dict(required=False, load_default=dict)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ResumeSectionCreateSchema(Schema):
    section_type = fields.String(
        required=True, validate=validate.OneOf(SECTION_TYPES)
    )
    heading = fields.String(required=False, allow_none=True)
    position = fields.Integer(required=False, load_default=0)
    content = fields.Dict(required=False, load_default=dict)


class ResumeSchema(Schema):
    id = fields.String(dump_only=True)
    title = fields.String(required=True, validate=validate.Length(min=1, max=255))
    template_id = fields.String(required=False, allow_none=True)
    contact_info = fields.Dict(required=False, load_default=dict)
    is_public = fields.Boolean(required=False, load_default=False)
    sections = fields.List(fields.Nested(ResumeSectionSchema), dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ResumeUpdateSchema(Schema):
    title = fields.String(required=False, validate=validate.Length(min=1, max=255))
    template_id = fields.String(required=False, allow_none=True)
    contact_info = fields.Dict(required=False)
    is_public = fields.Boolean(required=False)


class ResumeTemplateSchema(Schema):
    id = fields.String(dump_only=True)
    name = fields.String(required=True)
    description = fields.String(required=False, allow_none=True)
    config = fields.Dict(required=False, load_default=dict)
    is_premium = fields.Boolean(required=False, load_default=False)
