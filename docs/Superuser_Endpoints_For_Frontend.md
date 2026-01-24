# Superuser Endpoints (Frontend Integration)

Base path: /api/
Authentication: Bearer JWT in Authorization header for all endpoints except login.
Header format:
```
Authorization: Bearer <access_token>
```

---

## 1) Superuser Login
POST /api/superuser/login/

Auth: None

Request body:
```
{
  "username": "string",
  "password": "string"
}
```

Response 200 (success):
```
{
  "access": "<jwt_access>",
  "refresh": "<jwt_refresh>",
  "refresh_expires_at": "2026-01-23T10:00:00Z"
}
```

Response 400 (validation error):
```
{
  "detail": "Invalid credentials or insufficient permissions."
}
```

Errors:
- 400: Invalid credentials or missing fields

---

## 2) Superuser Logout
POST /api/superuser/logout/

Auth: Bearer access token (superuser)

Request body:
```
{
  "refresh": "<jwt_refresh>"
}
```

Response 205 (success):
```
{
  "detail": "Logged out successfully."
}
```

Response 400 (invalid token):
```
{
  "refresh": "Token is invalid or expired"
}
```

Errors:
- 400: Invalid refresh token

---

## 3) Superuser Profile (Logged-in Info)
GET /api/superuser/me/

Auth: Bearer access token (superuser)

Response 200 (success):
```
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "first_name": "",
  "last_name": "",
  "profile_image": "https://your-domain.com/media/superuser_profiles/1/avatar.png",
  "is_superuser": true,
  "is_staff": true,
  "is_active": true,
  "last_login": "2026-01-23T10:10:00Z",
  "date_joined": "2025-12-01T12:00:00Z"
}
```

Response 401 (unauthorized):
```
{
  "detail": "Authentication credentials were not provided."
}
```

Response 403 (forbidden):
```
{
  "detail": "You do not have permission to perform this action."
}
```

Errors:
- 401: Missing/invalid token
- 403: Not a superuser

---

## 4) Superuser Change Password
POST /api/superuser/change/password/

Auth: Bearer access token (superuser)

Request body:
```
{
  "old_password": "string",
  "new_password": "string",
  "confirm_new_password": "string"
}
```

Response 200 (success):
```
{
  "detail": "Password changed successfully."
}
```

Response 400 (validation error):
```
{
  "old_password": "Old password is incorrect."
}
```

Response 400 (password mismatch):
```
{
  "confirm_new_password": "Passwords do not match."
}
```

Response 400 (password policy):
```
{
  "new_password": [
    "This password is too short. It must contain at least 8 characters.",
    "This password is too common."
  ]
}
```

Response 401 (unauthorized):
```
{
  "detail": "Authentication credentials were not provided."
}
```

Response 403 (forbidden):
```
{
  "detail": "You do not have permission to perform this action."
}
```

---

## 5) Update Superuser Profile (same endpoint)
PATCH /api/superuser/me/
PUT /api/superuser/me/

Auth: Bearer access token (superuser)

Content-Type:
- For text-only updates: application/json
- For image upload: multipart/form-data

Request body (JSON example):
```
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "admin@example.com",
  "username": "admin"
}
```

Request body (multipart example):
```
profile_image: <file>
first_name: John
last_name: Doe
```

Response 200 (success):
```
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "profile_image": "https://your-domain.com/media/superuser_profiles/1/avatar.png",
  "is_superuser": true,
  "is_staff": true,
  "is_active": true,
  "last_login": "2026-01-23T10:10:00Z",
  "date_joined": "2025-12-01T12:00:00Z"
}
```

Response 400 (validation error):
```
{
  "email": ["Enter a valid email address."]
}
```

Response 400 (invalid file):
```
{
  "profile_image": ["Upload a valid image. The file you uploaded was either not an image or a corrupted image."]
}
```

Response 401 (unauthorized):
```
{
  "detail": "Authentication credentials were not provided."
}
```

Response 403 (forbidden):
```
{
  "detail": "You do not have permission to perform this action."
}
```

Errors:
- 400: Validation error (invalid email/username, invalid file, etc.)
- 401: Missing/invalid token
- 403: Not a superuser
