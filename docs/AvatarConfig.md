# DRF Avatar Configuration – Final Design Document

## Scope

This document defines:

* Django models
* Who can create/update each resource
* Dashboard flow
* Final endpoints
* Final response shape returned to **business details** and **admin login**

---

## Core Rules (Read This First)

1. **AI Engineer**

   * Creates & manages **Avatars**, **Voices**, **Contexts**
   * Syncs data from HeyGen
2. **Business Admin (Dashboard)**

   * Can only **select** avatar + voice
   * Cannot create or edit contexts
3. **Runtime (FastAPI)**

   * Only consumes final `avatarconfig`
4. **Flutter**

   * Saves config, never decides logic

---

## Models (Final)

### Avatar (Global – Managed by AI Engineer)

```python
class Avatar(models.Model):
    uuid_heygen = models.UUIDField(unique=True)
    name = models.CharField(max_length=255)
    preview_url = models.URLField(blank=True)

    default_voice = models.ForeignKey(
        "Voice",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="default_for_avatars"
    )

    created_at = models.DateTimeField(auto_now_add=True)
```

* Represents a HeyGen avatar
* **AI engineer only** can create/update
* Default voice is stored here

---

### Voice (Global – Managed by AI Engineer)

```python
class Voice(models.Model):
    uuid_heygen = models.UUIDField(unique=True)
    name = models.CharField(max_length=255)
    language = models.CharField(max_length=10)
    gender = models.CharField(max_length=10, choices=[
        ("male", "Male"),
        ("female", "Female"),
    ])

    avatar = models.ForeignKey(
        Avatar,
        related_name="voices",
        on_delete=models.CASCADE
    )
```

* Voices belong to one avatar
* Default voice is derived from `avatar.default_voice`
* No `is_default` field in DB (computed in serializer)

---

### Context (Business Scoped – Managed by AI Engineer)

```python
class Context(models.Model):
    uuid_heygen = models.UUIDField(unique=True)
    title = models.CharField(max_length=255)

    business = models.ForeignKey(
        Business,
        related_name="contexts",
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)
```

* Contexts are **per business**
* Only AI engineer can:

  * Create
  * Update
  * List
* Business cannot modify contexts

---

### Business Avatar Config (Selection Layer)

```python
class BusinessAvatarConfig(models.Model):
    business = models.OneToOneField(
        Business,
        related_name="avatar_config",
        on_delete=models.CASCADE
    )

    avatar = models.ForeignKey(Avatar, on_delete=models.PROTECT)
    context = models.ForeignKey(Context, on_delete=models.PROTECT)

    voice = models.ForeignKey(
        Voice,
        on_delete=models.SET_NULL
    )

    updated_at = models.DateTimeField(auto_now=True)
```

Rules:

* One config per business
* If `voice` is null → use `avatar.default_voice`
* Context must belong to the business
* Voice must belong to the avatar

---

## Permissions Summary

| Resource      | Who Can Create | Who Can Update | Who Can Read          |
| ------------- | -------------- | -------------- | --------------------- |
| Avatar        | AI Engineer    | AI Engineer    | Dashboard             |
| Voice         | AI Engineer    | AI Engineer    | Dashboard             |
| Context       | AI Engineer    | AI Engineer    | AI Engineer |
| Avatar Config | Superuser | Superuser | Superuser / business admin    |

---

## API Endpoints (Final)

### AI Engineer Endpoints (Superuser Only Permissions)

```http
POST   ai/avatars/
POST   ai/voices/
POST   ai/contexts/
GET    ai/contexts/?business_id={id}
```

Purpose:

* Sync from HeyGen
* Create contexts
* Maintain catalog

---

### Dashboard Endpoints (Business Selection)

#### List Avatars + Voices

```http
GET /api/dashboard/avatars/
```

Response includes:

* All avatars
* Voices per avatar
* Computed `is_default` per voice

#### Get Current Business Selection

```http
GET /api/dashboard/avatar/config/?business_id={id}
```

#### Update Business Selection

```http
POST /api/dashboard/avatar/config/
```

Payload:

```json
{
  "business_id": 1,
  "avatar_id": 2,
  "voice_id": 5,
  "context_id": 7
}
```

Validations:

* Voice belongs to avatar
* Context belongs to business

---

## What Business CANNOT Do

❌ Create contexts
❌ Modify prompts
❌ Add avatars
❌ Add voices
❌ See API keys

---

## Final Returned Data (IMPORTANT)

This is what **MUST** be returned in:

* Business details `api/dashboard/business/{id}`  
* Admin login response `api/admin/login/`

### Shape (FINAL – DO NOT CHANGE)

```json
"avatarconfig": {
  "avatar_uuid_heygen": "9650a758-1085-4d49-8bf3-f347565ec229",
  "avatar_name": "Support Agent",
  "avatar_preview_url": "https://...",

  "voice_uuid_heygen": "b139a8fe-7240-4454-ac37-8c68aebcee41",

  "context_uuid_heygen": "75568c4f-d599-4e1c-9ae2-9ac463f300df"
}
```

Notes:

* UUIDs are HeyGen UUIDs
* No internal IDs exposed

---
