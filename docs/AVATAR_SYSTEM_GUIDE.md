# Avatar System Implementation Guide

This guide details the integration and management of the Avatar System across three distinct platforms: the **AI Engineer Console**, the **Web Dashboard**, and the **Flutter Mobile App**.

---

## 1. AI Engineer Guide (Management)
**Role:** Superuser / System Admin  
**Responsibility:** Manage global voices/avatars and business-specific contexts.

### A. Endpoints
- **Voices (`/ai/voices/`)**: Create global HeyGen voices.
- **Avatars (`/ai/avatars/`)**: Create global avatars (requires `default_voice_id`).
- **Contexts (`/ai/contexts/`)**: Match a unique HeyGen Context to a Business (`business_id`).

### B. System Configuration
- **API Key**: Managed via **Django Admin -> HeyGen Global Config**. This is a system-wide singleton.
- **Initialization**: AI Engineers can force-set a business's avatar/voice using `POST /ai/config/`.

---

## 2. Web Dashboard Guide (Resource Selection)
**Role:** Business Admin (Web)  
**Responsibility:** Allow the business to choose their visual and vocal identity.

### A. Selection Workflow
1. **List Assets**: Call `GET /api/dashboard/avatars/` and `GET /api/dashboard/voices/`.
2. **Current Config**: Call `GET /api/dashboard/avatar/config/?business_id={id}` to see what is currently selected.
3. **Save Selection**: Call `POST /api/dashboard/avatar/config/` with the chosen `avatar_id` and `voice_id`.

---

## 3. Flutter App Guide (Consumption & Messaging)
**Role:** End User / Business Admin (Mobile)  
**Responsibility:** Authenticate, store identity settings, and power the AI chat.

### A. Authentication Flow
Flutter only needs to perform a standard admin login. All necessary avatar data is injected into the response.

**Path:** `POST /api/admin/login/`  
**Payload Received:**
```json
{
    "access": "jwt_token",
    "heygen_api_key": "M2ZkYz...", // Global system key
    "avatarconfig": {
        "avatar_uuid_heygen": "9650a758-...",
        "avatar_name": "Support Agent",
        "avatar_preview_url": "https://...",
        "voice_uuid_heygen": "b139a8fe-...",
        "context_uuid_heygen": "75568c4f-..."
    }
}
```

### B. Mandatory Local Storage
> [!IMPORTANT]
> Immediately after a successful login, the Flutter app **MUST** save the `heygen_api_key` and the `avatarconfig` object (specifically the UUID fields) into persistent storage (e.g., Hive or Shared Preferences).

### C. Runtime Usage (Messaging)
When calling any AI messaging or chat endpoints, the Flutter app retrieves the UUIDs from storage and sends them in the request body.

**Example Message Body:**
```json
{
    "message": "User query...",
    "avatar_uuid": "9650a758-...", // Sourced from App Storage
    "voice_uuid": "...",           // Sourced from App Storage
    "context_uuid": "...",         // Sourced from App Storage
    "api_key": "M2ZkYz..."         // Sourced from App Storage
}
```

---

## 4. Key Data Mapping

| Data Point | Origin | Lifecycle | Used By Flutter For |
| :--- | :--- | :--- | :--- |
| **API Key** | Django Admin | Only changes if key is rotated | HeyGen SDK / Auth |
| **Context** | AI Engineer API | Set once per business | Prompting / Knowledge Base |
| **Avatar/Voice** | Web Dashboard | Changed by Business Admin | Visuals & Audio |
