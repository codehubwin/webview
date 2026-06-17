# AI Resume Builder API

Base URL (dev): `http://localhost:5000`
All endpoints are versioned under `/api/v1`.

Interactive documentation is generated automatically:
- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`
- OpenAPI spec: `GET /openapi.json`

---

## Authentication

JWT (JSON Web Token) based, via `Flask-JWT-Extended`.

- **Access token** — short-lived (default 30 min), sent as `Authorization: Bearer <token>` on protected requests.
- **Refresh token** — long-lived (default 30 days), used only against `/api/v1/auth/refresh` to mint a new access token.

### Flow

```
1. POST /api/v1/auth/register  ──► { access_token, refresh_token, user }
   (or)
   POST /api/v1/auth/login     ──► { access_token, refresh_token, user }

2. Use access_token:
   GET /api/v1/resumes
   Header: Authorization: Bearer <access_token>

3. When access_token expires (401 token_expired):
   POST /api/v1/auth/refresh
   Header: Authorization: Bearer <refresh_token>
   ──► { access_token }
```

Passwords are hashed with `werkzeug.security` (PBKDF2). Tokens are signed with `JWT_SECRET_KEY`.

---

## Endpoints

### Health / Meta
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/health` | none | Liveness probe → `{ "status": "ok" }` |
| GET | `/api/v1/meta` | none | API version + available AI providers |

### Auth
| Method | Path | Auth | Body | Description |
|--------|------|------|------|-------------|
| POST | `/api/v1/auth/register` | none | `{ email, password, full_name? }` | Create account, returns tokens |
| POST | `/api/v1/auth/login` | none | `{ email, password }` | Authenticate, returns tokens |
| POST | `/api/v1/auth/refresh` | refresh token | — | New access token |
| GET | `/api/v1/auth/me` | access token | — | Current user |

### Resumes
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/resumes` | yes | List my resumes |
| POST | `/api/v1/resumes` | yes | Create resume `{ title, template_id?, contact_info?, is_public? }` |
| GET | `/api/v1/resumes/{id}` | yes | Get resume + sections |
| PATCH | `/api/v1/resumes/{id}` | yes | Update resume metadata |
| DELETE | `/api/v1/resumes/{id}` | yes | Delete resume |
| POST | `/api/v1/resumes/{id}/sections` | yes | Add section `{ section_type, heading?, position?, content? }` |
| PUT | `/api/v1/resumes/{id}/sections/{sid}` | yes | Replace section |
| DELETE | `/api/v1/resumes/{id}/sections/{sid}` | yes | Delete section |
| GET | `/api/v1/resumes/templates` | optional | List templates |

`section_type` ∈ `summary | experience | education | skills | projects | certifications | custom`.
Section `content` is a free-form JSON object so the schema can evolve without a migration per field.

---

## API Versioning Strategy

- Each major version is an isolated subpackage: `app/api/v1`, `app/api/v2`, …
- Each exposes `register_vN(api)` and prefixes routes with `/api/vN`.
- Versions run **side-by-side** — a new version is added rather than mutating an existing one, so older clients keep working.
- Backwards-compatible additions (new optional fields, new endpoints) may be made within a version. Breaking changes require a new version.

---

## Database Migration Strategy

- Managed by **Flask-Migrate (Alembic)**. Migration scripts live in `migrations/versions/` and are committed to version control.
- Generate after model changes: `flask db migrate -m "description"`.
- Apply: `flask db upgrade`. Roll back: `flask db downgrade`.
- Every schema change ships as a reviewed migration; never edit applied migrations — add a new one.
- Models use portable types (string UUID PKs, `JSON` columns) so the same migrations run on SQLite (dev) and PostgreSQL (prod).
- Deploy ordering: run `flask db upgrade` before starting the new app version.

---

## AI Abstraction Layer

The AI layer (`app/services/ai`) is **provider-agnostic**. The active provider is
chosen at runtime via `AI_PROVIDER` and resolved through a registry. The default
is the inert `mock` provider (no external calls). No vendor is hard-coded and no
AI generation features are implemented yet — only the seam exists. See
`GET /api/v1/meta` for the list of registered providers.

---

## Error Format

Errors are returned as JSON. Validation errors (from marshmallow) and
`flask-smorest` aborts follow:

```json
{ "code": 422, "status": "Unprocessable Entity", "errors": { "json": { "title": ["..."] } } }
```

Auth errors include a machine-readable `code` (`token_expired`, `token_invalid`,
`authorization_required`).
