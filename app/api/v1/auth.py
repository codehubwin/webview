"""Authentication endpoints: register, login, refresh, current user."""
from __future__ import annotations

from flask.views import MethodView
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)
from flask_smorest import Blueprint, abort

from app.extensions import db
from app.models.user import User
from app.schemas.auth import (
    AccessTokenSchema,
    LoginSchema,
    RegisterSchema,
    TokenSchema,
    UserSchema,
)

blp = Blueprint(
    "auth",
    "auth",
    url_prefix="/api/v1/auth",
    description="Registration and authentication",
)


def _issue_tokens(user: User) -> dict:
    return {
        "access_token": create_access_token(identity=user.id),
        "refresh_token": create_refresh_token(identity=user.id),
        "token_type": "bearer",
        "user": user,
    }


@blp.route("/register")
class Register(MethodView):
    @blp.arguments(RegisterSchema)
    @blp.response(201, TokenSchema)
    def post(self, payload):
        """Create a new account and return JWT tokens."""
        email = payload["email"].lower().strip()
        if db.session.query(User).filter_by(email=email).first():
            abort(409, message="An account with this email already exists.")

        user = User(email=email, full_name=payload.get("full_name"))
        user.set_password(payload["password"])
        db.session.add(user)
        db.session.commit()
        return _issue_tokens(user)


@blp.route("/login")
class Login(MethodView):
    @blp.arguments(LoginSchema)
    @blp.response(200, TokenSchema)
    def post(self, payload):
        """Authenticate with email + password and return JWT tokens."""
        email = payload["email"].lower().strip()
        user = db.session.query(User).filter_by(email=email).first()
        if user is None or not user.check_password(payload["password"]):
            abort(401, message="Invalid email or password.")
        if not user.is_active:
            abort(403, message="Account is disabled.")
        return _issue_tokens(user)


@blp.route("/refresh")
class Refresh(MethodView):
    @jwt_required(refresh=True)
    @blp.response(200, AccessTokenSchema)
    def post(self):
        """Exchange a refresh token for a new access token."""
        identity = get_jwt_identity()
        return {
            "access_token": create_access_token(identity=identity),
            "token_type": "bearer",
        }


@blp.route("/me")
class Me(MethodView):
    @jwt_required()
    @blp.response(200, UserSchema)
    def get(self):
        """Return the currently authenticated user."""
        user = db.session.get(User, get_jwt_identity())
        if user is None:
            abort(404, message="User not found.")
        return user
