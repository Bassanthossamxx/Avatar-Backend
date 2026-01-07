# Avatar System Implementation Guide

This document outlines the final implementation of the Avatar System, detailing how AI Engineers manage resources and how the Flutter Dashboard interacts with the system.

## 1. Overview

The system divides responsibilities into two distinct roles:
- **AI Engineer (Superuser):** Manages global assets (Avatars, Voices) and business-specific logic (Contexts).
- **Dashboard (Business Admin):** Selects the preferred Avatar and Voice for their business.

---

## 2. AI Engineer Guide

**Role:** Superuser
**Auth Header:** `Authorization: Bearer <superuser_token>`

### Responsibilities
1. Create **Voices** (Global)
2. Create **Avatars** and assign a default voice (Global)
3. Create **Contexts** for specific businesses (Business Scoped)
4. (Optional) Set up the initial configuration for a business.

### API Endpoints

#### Voices (Standalone)
*   **Create:** `POST /ai/voices/`
    *   `uuid_heygen` (String, Unique), `name`, `language`, `gender` (male/female)
    *   *Note:* `is_default` field has been removed. Default status is handled by the Avatar's selection.
*   **List:** `GET /ai/voices/`
*   **Update/Delete:** `PUT/DELETE ai/voices/{id}/`

#### Avatars
*   **Create:** `POST /ai/avatars/`
    *   `uuid_heygen` (String, Unique), `name`, `preview_url` (String, URL format optional)
    *   `default_voice_id` (Required - ID from Voices table)
*   **List:** `GET /ai/avatars/` (Returns avatars with distinct `default_voice` details)
*   **Update/Delete:** `PUT/DELETE /ai/avatars/{id}/`

#### Contexts (Business Scoped)
*   **Create:** `POST /ai/contexts/`
    *   `uuid_heygen` (String, Unique), `title`
    *   `business_id` (ID of the business)
*   **List:** `GET /ai/contexts/?business_id={id}`
*   **Update/Delete:** `PUT/DELETE /ai/contexts/{id}/`

#### Full Configuration Control
AI Engineers can set the **Context** for a business configuration. The Dashboard cannot touch the context.

*   **Create/Update Config:** `POST /ai/config/`
    ```json
    {
      "business_id": 1,
      "avatar_id": 10,
      "voice_id": 5,
      "context_id": 3
    }
    ```
    *Validation:* Context must belong to the specified business.

---

## 3. Flutter / Dashboard Guide

**Role:** Business Admin
**Auth:** Authenticated User

### Responsibilities
1. View available Avatars and Voices.
2. Select an Avatar and Voice combination for the business.
3. **Cannot** create or select Contexts (this is handled by AI Engineers).

### API Endpoints

#### 1. Fetch Resources
To define the selection UI:

*   **List Avatars:** `GET /api/dashboard/avatars/`
    *   Use this to show the carousel/grid of avatars.
    *   Each avatar object includes its `default_voice`.
*   **List Voices:** `GET /api/dashboard/voices/`
    *   Use this if you want to allow overriding the default voice.

#### 2. Get Current Configuration
*   **Endpoint:** `GET /api/dashboard/avatar/config/?business_id={id}`
*   **Response:**
    ```json
    {
        "id": 1,
        "business": 1,
        "avatar": { ... },
        "voice": { ... },
        "context": { ... },  // Read-only for dashboard
        "updated_at": "..."
    }
    ```

#### 3. Save Configuration (Selection)
*   **Endpoint:** `POST /api/dashboard/avatar/config/`
*   **Payload:**
    ```json
    {
        "business_id": 1,
        "avatar_id": 10,  // ID of selected avatar
        "voice_id": 5     // ID of selected voice
    }
    ```
    *   **Note:** You do NOT send `context_id`. The backend preserves the existing context set by the AI Engineer.
    *   **Error Handling:** If no config exists (i.e., AI Engineer hasn't set a context yet), this endpoint will return 404. The logic requires an initial setup by the AI Engineer.

---

## 4. Consumption (Runtime)

The final configuration is exposed in two key places for the application runtime.

### Data Shape
The `avatarconfig` object contains **HeyGen UUIDs** only (no internal database IDs).

```json
"avatarconfig": {
    "avatar_uuid_heygen": "9650a758-...",
    "avatar_name": "Support Agent",
    "avatar_preview_url": "https://...",
    "voice_uuid_heygen": "b139a8fe-...",
    "context_uuid_heygen": "75568c4f-..."
}
```

### Locations
1.  **Admin Login:** `POST /api/admin/login/`
    *   The response now includes the `avatarconfig` key alongside tokens.
2.  **Business Details:** `GET /api/dashboard/business/{id}/`
    *   The `Business` object includes the `avatarconfig` key.

If no configuration is set, `avatarconfig` will be `null`.
