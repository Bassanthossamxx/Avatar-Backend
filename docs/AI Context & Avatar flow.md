# AI Engineer: Context & Avatar Setup Flow

This document explains what the **AI Engineer** must do in this backend to keep HeyGen **Context** and **Avatar** data correct for each business with sugesation for generate context flow.

## Authentication (Required)
All AI endpoints require a **superuser** JWT.

### Login
`POST /api/superuser/login/`

Body example:
```json
{
	"email": "YOUR_SUPERUSER_EMAIL",
	"password": "YOUR_PASSWORD"
}
```

Response:
- `access` (Bearer token)
- `refresh`

Use the access token in headers:
- `Authorization: Bearer <access>`

## 1) Context: One Per Business (Create once, update only)

### Rules
- Every business must have **at most one** context.
- Context **cannot be deleted**.
- Context **cannot change its business**.
- **Create** via `POST` only if the business does not have a context.
- **Update** via `PUT/PATCH` only.

### Create Context (only if missing)
`POST /ai/contexts/`

Body:
```json
{
	"business_id": 123,
	"uuid_heygen": "heygen-context-uuid",
	"title": "Small title"
}
```

Responses:
- `201 Created` → created successfully
- `409 Conflict` → context already exists for this business, and response returns `context_id` (use it to update)

### Update Context (only via PUT/PATCH)
`PATCH /ai/contexts/{id}/` or `PUT /ai/contexts/{id}/`

Body (NO business field in body):
```json
{
	"uuid_heygen": "heygen-context-uuid",
	"title": "Updated title"
}
```

Notes:
- Do NOT send `business` or `business_id` in the update body.

## 2) Avatar Catalog (Global)

### Rules
- Avatars are **global** (not per business).
- Avatar has:
	- `uuid_heygen`
	- `name`
	- `preview_url`
- There is **NO default voice** on avatar.

### Create Avatar
`POST /ai/avatars/`

Body:
```json
{
	"uuid_heygen": "heygen-avatar-uuid",
	"name": "Avatar Name",
	"preview_url": "https://.../preview.webp"
}
```

### Update / Delete Avatar
`PUT/PATCH/DELETE /ai/avatars/{id}/`

These require superuser access.


## 3) What Flutter Receives (Login + Business Details)

### Admin Login response
`POST /api/admin/login/` returns:
- `avatarconfig` object with:
	- `avatar_id` (HeyGen avatar UUID)
	- `context_id` (HeyGen context UUID)
	- `voice_id` (HeyGen voice UUID) **only if exists**
- `heygen_api_key` (global key)
and return it for you in heygen/session to generate for him session token

### Business details (Dashboard)
`GET /api/dashboard/business/{id}/` returns:
- `avatarconfig` with the same rules (always avatar_id + context_id; voice_id only when exists)
- `heygen_api_key`

## 4) FastAPI Integration Flow (High Level)

Your FastAPI service should follow this logic:

### A) New Business
1) Business created in dashboard
2) Knowledge Base (KB) uploaded / created
3) Create HeyGen context (HeyGen API)
4) Call backend to store it:
	 - `POST /ai/contexts/` with `business_id`, `uuid_heygen`, `title`

### B) Existing Business
1) Check if KB/questions changed
2) If changed:
	 - create a NEW HeyGen context in HeyGen
	 - update backend stored context:
		 - `PATCH /ai/contexts/{context_id}/` with new `uuid_heygen` + updated `title`
3) If not changed: do nothing

### C) Start Session Flow (suggestion)
When Flutter opens app call `avatar/context` (FastAPI):
- if business has no context yet → create HeyGen context + `POST /ai/contexts/` with sucess message go to login
- else → reuse existing context unless KB changed with sucess message go to login
