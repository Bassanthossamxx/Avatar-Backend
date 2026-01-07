# Avatar System Implementation Guide

This document outlines the final implementation of the Avatar System, detailing how AI Engineers manage resources and how the Flutter Dashboard interacts with the system.

## 1. Overview

The system divides responsibilities into two distinct roles:
- **AI Engineer (Superuser):** Manages global assets (Avatars, Voices) and business-specific logic (Contexts).
- **Dashboard (Business Admin):** Selects the preferred Avatar and Voice for their business.

### Key Architectural Rule: Detached Context
The **Context** is a business-wide setting managed solely by AI Engineers. It is **not** part of the Avatar/Voice selection process. Each business has exactly one context record.

---

## 2. AI Engineer Guide

**Role:** Superuser
**Auth Header:** `Authorization: Bearer <superuser_token>`

### Responsibilities
1. Create **Voices** (Global)
2. Create **Avatars** and assign a default voice (Global)
3. Create a **Context** for a specific business (one per business)
4. Set up the initial Avatar/Voice configuration for a business.

### API Endpoints

#### Voices (Standalone)
*   **Create:** `POST /ai/voices/`
    *   `uuid_heygen` (String, Unique), `name`, `language`, `gender` (male/female)
*   **List:** `GET /ai/voices/`
*   **Update/Delete:** `PUT/DELETE /ai/voices/{id}/`

#### Avatars
*   **Create:** `POST /ai/avatars/`
    *   `uuid_heygen` (String, Unique), `name`, `preview_url` (String)
    *   `default_voice_id` (Required - ID from Voices table)
*   **List:** `GET /ai/avatars/`
*   **Update/Delete:** `PUT/DELETE /ai/avatars/{id}/`

#### Contexts (Business Scoped)
*   **Create:** `POST /ai/contexts/`
    *   `uuid_heygen` (String, Unique), `title`, `business_id` (ID)
    *   *Note:* Each business can have only ONE context (One-to-One relationship).
*   **List:** `GET /ai/contexts/?business_id={id}`
*   **Update/Delete:** `PUT/DELETE /ai/contexts/{id}/`

#### HeyGen Global API Key
Managed as a singleton (only one record).
*   **Create/Update:** `POST /ai/heygen/config/`
    *   `api_key` (String)
*   **View:** `GET /ai/heygen/config/`

#### Configuration Control
Used to select which Avatar and Voice a business uses.

*   **Create/Update Config:** `POST /ai/config/`
    ```json
    {
      "business_id": 1,
      "avatar_id": 10,
      "voice_id": 5
    }
    ```
    *Note:* `context_id` is NOT passed here. It is fetched automatically from the business.

---

## 3. Flutter / Dashboard Guide

**Role:** Business Admin
**Auth:** Authenticated User

### Responsibilities
1. View available Avatars and Voices.
2. Select an Avatar and Voice combination for the business.

### API Endpoints

#### 1. Fetch Resources
To define the selection UI:
*   **List Avatars:** `GET /api/dashboard/avatars/`
*   **List Voices:** `GET /api/dashboard/voices/`

#### 2. Get Current Configuration
*   **Endpoint:** `GET /api/dashboard/avatar/config/?business_id={id}`
*   **Response:**
    ```json
    {
        "id": 1,
        "business": 1,
        "avatar": { ... },
        "voice": { ... },
        "context": { ... },  // Fetched dynamically from Business model
        "updated_at": "..."
    }
    ```

#### 3. Save Configuration (Selection)
*   **Endpoint:** `POST /api/dashboard/avatar/config/`
*   **Payload:**
    ```json
    {
        "business_id": 1,
        "avatar_id": 10,
        "voice_id": 5
    }
    ```
    *   **Logic:** This only updates the selection of Avatar and Voice. It does **not** affect the Context.

---

## 4. Consumption (Runtime)

The final configuration is exposed in **Admin Login** and **Business Details** responses.

### Data Shape
The `avatarconfig` object contains **HeyGen UUIDs** only.

```json
"avatarconfig": {
    "avatar_uuid_heygen": "9650a758-...",
    "avatar_name": "Support Agent",
    "avatar_preview_url": "https://...",
    "voice_uuid_heygen": "b139a8fe-...",
    "context_uuid_heygen": "75568c4f-...",
    "heygen_api_key": "M2ZkYz..." 
}
```

In the **Admin Login** response, it is also available at the top level:
```json
{
    "access": "...",
    "refresh": "...",
    "avatarconfig": { ... },
    "heygen_api_key": "M2ZkYz..."
}
```

If the business has no `BusinessAvatarConfig` record, `avatarconfig` will be `null`.
If the business has a config but no linked `Context`, `context_uuid_heygen` will be `null`.
