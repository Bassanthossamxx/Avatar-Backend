# clients ,Business, Admins & Dashboard  — API Documentation

```
Base URL: /api/
```

**Version:** 1.0  
**Audience:** Frontend & Flutter Developers  
**Authentication:** JWT (Role-based)

---

## Terminology

> [!NOTE]
> **Important Definitions:**
> - **Business** = Tenant (the company/organization that will subscribe with us)
> - **Admins** = End Users (who will use the app)
> - **Superuser** = Dashboard Admin (platform administrator with full access)

---

# Authentication Overview

## Authentication Types

### 1. Superuser Authentication (Core App)
```
Authorization: Bearer <access_token>
Permissions: IsAuthenticated + IsSuperUser
```

### 2. Admin Authentication (Admins App)
```
Authorization: Bearer <access_token>
Permissions: IsAuthenticated (admin_id in token)
```

### Common Error Responses

#### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

#### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

# 1. Dashboard Authentication

Base URL: `/api/dashboard/`

> to create new admin need to use terminal command : `` python manage.py createsuperuser ``
## POST /superuser/login/

Login for platform superusers (dashboard admins).

### Authentication
- **Required:** No (public endpoint)

### Request Body

| Field    | Type   | Required | Description              |
| -------- | ------ | -------- | ------------------------ |
| username | string | Yes      | Superuser username       |
| password | string | Yes      | Superuser password       |

### Example Request

```json
{
  "username": "admin",
  "password": "securepassword123"
}
```

### Success Response (200 OK)

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_expires_at": "2025-12-26T14:24:56Z"
}
```

### Error Responses

#### 400 Bad Request — Invalid Credentials
```json
{
  "non_field_errors": ["Invalid credentials or insufficient permissions."]
}
```

#### 400 Bad Request — Missing Fields
```json
{
  "username": ["This field is required."],
  "password": ["This field is required."]
}
```

---

## POST /superuser/logout/

Logout and blacklist refresh token.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsAuthenticated

### Request Body

| Field   | Type   | Required | Description    |
| ------- | ------ | -------- | -------------- |
| refresh | string | Yes      | Refresh token  |

### Example Request

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### Success Response (205 Reset Content)

```json
{
  "detail": "Logged out successfully."
}
```

### Error Responses

#### 400 Bad Request — Invalid Token
```json
{
  "refresh": ["Token is invalid or expired"]
}
```

---

# 2. Admins App — Business Admin Management

Base URL: `/api/dashboard/`

> [!IMPORTANT]
> All admin management endpoints (create, update, delete, list) require **Superuser** permissions.
> Login and logout endpoints are public or require only admin authentication >> flutter developer endpoints .

---

## POST /dashboard/admin/create/
Create a new business admin (end user) >> dashboard admin access only.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field     | Type    | Required | Description                        |
| --------- | ------- | -------- | ---------------------------------- |
| business  | integer | Yes      | Business ID (tenant)               |
| full_name | string  | Yes      | Admin's full name                  |
| email     | string  | Yes      | Admin's email (must be unique)     |
| password  | string  | Yes      | Admin's password (write-only)      |

### Example Request

```json
{
  "business": 1,
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "password": "securepass123"
}
```

### Success Response (201 Created)

```json
{
  "detail": "Admin created successfully",
  "admin": {
    "id": 5,
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "business": 1,
    "business_name": "Tech Solutions Inc",
    "is_active": true,
    "created_at": "2025-11-26T12:00:00Z",
    "updated_at": "2025-11-26T12:00:00Z"
  }
}
```

### Error Responses

#### 400 Bad Request — Max Admins Reached
```json
{
  "detail": "This business has reached its maximum admin limit."
}
```

#### 400 Bad Request — Email Already Exists
```json
{
  "email": ["business admin with this email already exists."]
}
```

#### 400 Bad Request — Missing Fields
```json
{
  "business": ["This field is required."],
  "email": ["This field is required."]
}
```

---

## PUT /dashboard/admin/manage/

Update an existing admin >> dashboard admin only access.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field     | Type    | Required | Description                   |
| --------- | ------- | -------- | ----------------------------- |
| id        | integer | Yes      | Admin ID to update            |
| full_name | string  | No       | Updated full name             |
| email     | string  | No       | Updated email                 |
| is_active | boolean | No       | Active status                 |

> [!WARNING]
> All fields in the response are **read-only**. Only `id` is required in the request to identify which admin to update.

### Example Request

```json
{
  "id": 5,
  "full_name": "John Smith",
  "is_active": false
}
```

### Success Response (200 OK)

```json
{
  "detail": "Admin updated successfully",
  "admin": {
    "id": 5,
    "full_name": "John Smith",
    "email": "john.doe@example.com",
    "business": 1,
    "business_name": "Tech Solutions Inc",
    "is_active": false,
    "created_at": "2025-11-26T12:00:00Z",
    "updated_at": "2025-11-26T14:30:00Z"
  }
}
```

### Error Responses

#### 400 Bad Request — Missing ID
```json
{
  "detail": "id is required"
}
```

#### 404 Not Found
```json
{
  "detail": "Not found."
}
```

---

## DELETE /dashboard/admin/manage/

Delete an admin and deactivate all their sessions >> dashboard admin only.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field | Type    | Required | Description        |
| ----- | ------- | -------- | ------------------ |
| id    | integer | Yes      | Admin ID to delete |

### Example Request

```json
{
  "id": 5
}
```

### Success Response (200 OK)

```json
{
  "detail": "Admin deleted successfully"
}
```

### Error Responses

#### 400 Bad Request — Missing ID
```json
{
  "detail": "id is required"
}
```

#### 404 Not Found
```json
{
  "detail": "Admin not found"
}
```

---

## GET /dashboard/admins/

List all admins for a specific business >> dashboard admin only.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Query Parameters

| Param    | Type    | Required | Description                  |
| -------- | ------- | -------- | ---------------------------- |
| business | integer | Yes      | Business ID to filter admins |

### Example Request

```
GET /api/dashboard/admins/?business=1
```

### Success Response (200 OK)

```json
[
  {
    "id": 5,
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "business": 1,
    "business_name": "Tech Solutions Inc",
    "is_active": true,
    "created_at": "2025-11-26T12:00:00Z",
    "updated_at": "2025-11-26T12:00:00Z"
  },
  {
    "id": 6,
    "full_name": "Jane Smith",
    "email": "jane.smith@example.com",
    "business": 1,
    "business_name": "Tech Solutions Inc",
    "is_active": true,
    "created_at": "2025-11-25T10:00:00Z",
    "updated_at": "2025-11-25T10:00:00Z"
  }
]
```

### Error Responses

#### 400 Bad Request — Missing Business Param
```json
{
  "detail": "business param required"
}
```

---

## POST /admin/login/

Login for business admins (end users). Enforces single-device login >> flutter developer only -App login-.

### Authentication
- **Required:** No (public endpoint)

### Request Body

| Field    | Type   | Required | Description    |
| -------- | ------ | -------- | -------------- |
| email    | string | Yes      | Admin email    |
| password | string | Yes      | Admin password |

### Example Request

```json
{
  "email": "john.doe@example.com",
  "password": "securepass123"
}
```

### Success Response (200 OK)

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "device_count": 1,
  "admin": {
    "id": 5,
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "business": 1
  }
}
```

> [!NOTE]
> The JWT tokens include `admin_id` in the payload for authentication.

### Error Responses

#### 400 Bad Request — Missing Fields
```json
{
  "detail": "email and password required"
}
```

#### 400 Bad Request — Invalid Credentials
```json
{
  "detail": "Invalid email or password"
}
```

#### 409 Conflict — Already Logged In
```json
{
  "detail": "Admin already logged in on another device."
}
```

> [!CAUTION]
> Single-device enforcement: If an admin tries to login from a different device, they will receive a 409 error. The previous session must be logged out first.

---

## POST /admin/logout/

Logout admin and invalidate all sessions >> flutter developer only -App logout-.

### Authentication
- **Required:** No (uses refresh token)

### Request Body

| Field   | Type   | Required | Description   |
| ------- | ------ | -------- | ------------- |
| refresh | string | Yes      | Refresh token |

### Example Request

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### Success Response (205 Reset Content)

```json
{
  "detail": "Logged out successfully"
}
```

### Error Responses

#### 400 Bad Request — Missing Token
```json
{
  "detail": "refresh token required"
}
```

#### 400 Bad Request — Invalid Token
```json
{
  "detail": "Invalid refresh token"
}
```

---

# 3. Business App — Tenant Management "Dashboard only"

Base URL: `/api/dashboard/`

> [!IMPORTANT]
> All business app endpoints require **Superuser** permissions.

---

## GET /business/

List all businesses (tenants).

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Query Parameters

None. Returns all businesses ordered by `name_en`.

### Example Request

```
GET /api/dashboard/business/
```

### Success Response (200 OK)

```json
[
  {
    "id": 1,
    "name_en": "Tech Solutions Inc",
    "name_ar": "شركة الحلول التقنية",
    "category": "technology"
  },
  {
    "id": 2,
    "name_en": "Healthcare Plus",
    "name_ar": "الرعاية الصحية بلس",
    "category": "healthcare"
  }
]
```

---

## POST /business/

Create a new business (tenant).

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field                      | Type    | Required | Description                           |
| -------------------------- | ------- | -------- | ------------------------------------- |
| name_en                    | string  | Yes      | Business name (English)               |
| name_ar                    | string  | Yes      | Business name (Arabic)                |
| legal_name_en              | string  | No       | Legal name (English)                  |
| legal_name_ar              | string  | No       | Legal name (Arabic)                   |
| tax_number                 | string  | No       | Tax registration number               |
| commercial_register_number | string  | No       | Commercial registration number        |
| domain_url                 | string  | No       | Business website URL                  |
| country                    | string  | No       | Country                               |
| city                       | string  | No       | City                                  |
| address                    | string  | No       | Physical address                      |
| category                   | string  | No       | Business category (see choices below) |
| max_admins                 | integer | No       | Maximum admins allowed (default: 1)   |

### Category Choices

- `finance`
- `healthcare`
- `education`
- `technology`
- `retail`
- `manufacturing`
- `hospitality`
- `transportation`
- `real_estate`
- `other` (default)

### Example Request

```json
{
  "name_en": "Tech Solutions Inc",
  "name_ar": "شركة الحلول التقنية",
  "legal_name_en": "Tech Solutions Incorporated",
  "legal_name_ar": "شركة الحلول التقنية المحدودة",
  "tax_number": "123456789",
  "commercial_register_number": "CR-987654",
  "domain_url": "https://techsolutions.com",
  "country": "Saudi Arabia",
  "city": "Riyadh",
  "address": "King Fahd Road, Building 42",
  "category": "technology",
  "max_admins": 5
}
```

### Success Response (201 Created)

```json
{
  "id": 1,
  "name_en": "Tech Solutions Inc",
  "name_ar": "شركة الحلول التقنية",
  "legal_name_en": "Tech Solutions Incorporated",
  "legal_name_ar": "شركة الحلول التقنية المحدودة",
  "tax_number": "123456789",
  "commercial_register_number": "CR-987654",
  "domain_url": "https://techsolutions.com",
  "country": "Saudi Arabia",
  "city": "Riyadh",
  "address": "King Fahd Road, Building 42",
  "category": "technology",
  "max_admins": 5,
  "created_at": "2025-11-26T12:00:00Z",
  "updated_at": "2025-11-26T12:00:00Z"
}
```

### Error Responses

#### 400 Bad Request — Missing Required Fields
```json
{
  "name_en": ["This field is required."],
  "name_ar": ["This field is required."]
}
```

---

## GET /business/<id>/

Retrieve detailed information about a specific business, including recent payments and clients.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Business ID |

### Example Request

```
GET /api/dashboard/business/1/
```

### Success Response (200 OK)

```json
{
  "id": 1,
  "name_en": "Tech Solutions Inc",
  "name_ar": "شركة الحلول التقنية",
  "legal_name_en": "Tech Solutions Incorporated",
  "legal_name_ar": "شركة الحلول التقنية المحدودة",
  "tax_number": "123456789",
  "commercial_register_number": "CR-987654",
  "domain_url": "https://techsolutions.com",
  "country": "Saudi Arabia",
  "city": "Riyadh",
  "address": "King Fahd Road, Building 42",
  "category": "technology",
  "max_admins": 5,
  "created_at": "2025-11-26T12:00:00Z",
  "updated_at": "2025-11-26T12:00:00Z",
  "payments": [
    {
      "id": 10,
      "amount_paid": 5000,
      "payment_method": "credit_card",
      "payment_date": "2025-11-20T10:00:00Z",
      "note": "Monthly subscription",
      "created_at": "2025-11-20T10:00:00Z",
      "updated_at": "2025-11-20T10:00:00Z"
    }
  ],
  "clients": [
    {
      "id": 15,
      "name": "Ahmed Ali",
      "email": "ahmed@example.com",
      "phone": "+966501234567",
      "business": 1,
      "created_at": "2025-11-15T08:00:00Z",
      "updated_at": "2025-11-15T08:00:00Z"
    }
  ]
}
```

> [!NOTE]
> The `payments` array shows only the **5 most recent** payments, ordered by payment date (descending).

### Error Responses

#### 404 Not Found
```json
{
  "detail": "Not found."
}
```

---

## PUT /business/<id>/

Update an existing business (full update).

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Business ID |

### Request Body

Same fields as POST /business/ (all fields required for PUT).

### Example Request

```json
{
  "name_en": "Tech Solutions International",
  "name_ar": "شركة الحلول التقنية الدولية",
  "legal_name_en": "Tech Solutions Incorporated",
  "legal_name_ar": "شركة الحلول التقنية المحدودة",
  "tax_number": "123456789",
  "commercial_register_number": "CR-987654",
  "domain_url": "https://techsolutions.com",
  "country": "Saudi Arabia",
  "city": "Riyadh",
  "address": "King Fahd Road, Building 42",
  "category": "technology",
  "max_admins": 10
}
```

### Success Response (200 OK)

Returns the updated business object (same format as GET /business/<id>/).

---

## PATCH /business/<id>/

Partially update a business.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Business ID |

### Request Body

Any subset of fields from POST /business/. Only provided fields will be updated.

### Example Request

```json
{
  "max_admins": 10,
  "city": "Jeddah"
}
```

### Success Response (200 OK)

Returns the updated business object.

---

## DELETE /business/<id>/

Delete a business and all related data.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Business ID |

### Example Request

```
DELETE /api/dashboard/business/1/
```

### Success Response (204 No Content)

No response body.

> [!CAUTION]
> Deleting a business will cascade delete all related admins, clients, payments, and other associated data.

---

# 4. Business Payments

Base URL: `/api/dashboard/business/payments/`

---

## GET /business/payments/

List all payments, optionally filtered by business.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Query Parameters

| Param    | Type    | Required | Description                    |
| -------- | ------- | -------- | ------------------------------ |
| business | integer | No       | Filter payments by business ID |

### Example Request

```
GET /api/dashboard/business/payments/?business=1
```

### Success Response (200 OK)

```json
[
  {
    "id": 10,
    "amount_paid": 5000,
    "payment_method": "credit_card",
    "payment_date": "2025-11-20T10:00:00Z",
    "note": "Monthly subscription",
    "created_at": "2025-11-20T10:00:00Z",
    "updated_at": "2025-11-20T10:00:00Z"
  },
  {
    "id": 9,
    "amount_paid": 3000,
    "payment_method": "bank_transfer",
    "payment_date": "2025-10-20T10:00:00Z",
    "note": "",
    "created_at": "2025-10-20T10:00:00Z",
    "updated_at": "2025-10-20T10:00:00Z"
  }
]
```

---

## POST /business/payments/

Create a new payment record.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field          | Type    | Required | Description                           |
| -------------- | ------- | -------- | ------------------------------------- |
| business_id    | integer | Yes      | Business ID                           |
| amount_paid    | integer | Yes      | Payment amount (positive integer)     |
| payment_method | string  | Yes      | Payment method (see choices below)    |
| payment_date   | string  | No       | ISO 8601 datetime (defaults to now)   |
| note           | string  | No       | Additional notes                      |

### Payment Method Choices

- `credit_card`
- `bank_transfer`
- `cash`

### Example Request

```json
{
  "business_id": 1,
  "amount_paid": 5000,
  "payment_method": "credit_card",
  "payment_date": "2025-11-20T10:00:00Z",
  "note": "Monthly subscription"
}
```

### Success Response (201 Created)

```json
{
  "id": 10,
  "amount_paid": 5000,
  "payment_method": "credit_card",
  "payment_date": "2025-11-20T10:00:00Z",
  "note": "Monthly subscription",
  "created_at": "2025-11-20T10:00:00Z",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

### Error Responses

#### 400 Bad Request — Missing Fields
```json
{
  "business_id": ["This field is required."],
  "amount_paid": ["This field is required."]
}
```

#### 404 Not Found — Invalid Business
```json
{
  "detail": "Not found."
}
```

---

## GET /business/payments/<id>/

Retrieve a specific payment record.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Payment ID  |

### Success Response (200 OK)

Returns a single payment object (same format as POST response).

---

## PUT /business/payments/<id>/

Update a payment record (full update).

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

Same fields as POST (excluding business_id).

---

## PATCH /business/payments/<id>/

Partially update a payment record.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Example Request

```json
{
  "note": "Updated payment note"
}
```

---

## DELETE /business/payments/<id>/

Delete a payment record.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Success Response (204 No Content)

No response body.

---

# 5. Clients "person we contact with"

Base URL: `/api/dashboard/clients/`

> [!NOTE]
> Clients are the people/contacts associated with each business (tenant).

---

## GET /clients/

List all clients, optionally filtered by business.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Query Parameters

| Param    | Type    | Required | Description                  |
| -------- | ------- | -------- | ---------------------------- |
| business | integer | No       | Filter clients by business ID |

### Example Request

```
GET /api/dashboard/clients/?business=1
```

### Success Response (200 OK)

```json
[
  {
    "id": 15,
    "name": "Ahmed Ali",
    "email": "ahmed@example.com",
    "phone": "+966501234567",
    "business": 1,
    "created_at": "2025-11-15T08:00:00Z",
    "updated_at": "2025-11-15T08:00:00Z"
  },
  {
    "id": 14,
    "name": "Sara Mohammed",
    "email": "sara@example.com",
    "phone": "+966509876543",
    "business": 1,
    "created_at": "2025-11-10T08:00:00Z",
    "updated_at": "2025-11-10T08:00:00Z"
  }
]
```

---

## POST /clients/

Create a new client.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field       | Type    | Required | Description           |
| ----------- | ------- | -------- | --------------------- |
| business_id | integer | Yes      | Business ID (tenant)  |
| name        | string  | Yes      | Client's full name    |
| email       | string  | No       | Client's email        |
| phone       | string  | Yes      | Client's phone number |

### Example Request

```json
{
  "business_id": 1,
  "name": "Ahmed Ali",
  "email": "ahmed@example.com",
  "phone": "+966501234567"
}
```

### Success Response (201 Created)

```json
{
  "id": 15,
  "name": "Ahmed Ali",
  "email": "ahmed@example.com",
  "phone": "+966501234567",
  "business": 1,
  "created_at": "2025-11-15T08:00:00Z",
  "updated_at": "2025-11-15T08:00:00Z"
}
```

### Error Responses

#### 400 Bad Request — Missing Fields
```json
{
  "business_id": ["This field is required."],
  "name": ["This field is required."],
  "phone": ["This field is required."]
}
```

---

## GET /clients/<id>/

Retrieve a specific client.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### URL Parameters

| Param | Type    | Description |
| ----- | ------- | ----------- |
| id    | integer | Client ID   |

### Success Response (200 OK)

Returns a single client object.

---

## PUT /clients/<id>/

Update a client (full update).

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Request Body

| Field | Type   | Required | Description           |
| ----- | ------ | -------- | --------------------- |
| name  | string | Yes      | Client's full name    |
| email | string | No       | Client's email        |
| phone | string | Yes      | Client's phone number |

> [!WARNING]
> You **cannot** change the `business_id` of a client. Attempting to do so will result in an error.

### Error Responses

#### 400 Bad Request — Attempting to Change Business
```json
{
  "business_id": ["Client cannot move to a different business."]
}
```

---

## PATCH /clients/<id>/

Partially update a client.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Example Request

```json
{
  "phone": "+966501111111"
}
```

---

## DELETE /clients/<id>/

Delete a client.

### Authentication
- **Required:** Yes (Bearer token)
- **Permissions:** IsSuperUser

### Success Response (204 No Content)

No response body.

---
## Summary Table

### Endpoint Overview

| Endpoint                         | Method | Auth Required | Permission  | Purpose                        |
| -------------------------------- | ------ | ------------- | ----------- | ------------------------------ |
| `/superuser/login/`              | POST   | No            | Public      | Superuser authentication       |
| `/superuser/logout/`             | POST   | Yes           | Any         | Superuser logout               |
| `/dashboard/admin/create/`       | POST   | Yes           | Superuser   | Create business admin          |
| `/dashboard/admin/manage/`       | PUT    | Yes           | Superuser   | Update business admin          |
| `/dashboard/admin/manage/`       | DELETE | Yes           | Superuser   | Delete business admin          |
| `/dashboard/admins/`             | GET    | Yes           | Superuser   | List admins for business       |
| `/admin/login/`                  | POST   | No            | Public      | Admin authentication           |
| `/admin/logout/`                 | POST   | No            | Public      | Admin logout                   |
| `/business/`                     | GET    | Yes           | Superuser   | List all businesses            |
| `/business/`                     | POST   | Yes           | Superuser   | Create business                |
| `/business/<id>/`                | GET    | Yes           | Superuser   | Get business details           |
| `/business/<id>/`                | PUT    | Yes           | Superuser   | Update business (full)         |
| `/business/<id>/`                | PATCH  | Yes           | Superuser   | Update business (partial)      |
| `/business/<id>/`                | DELETE | Yes           | Superuser   | Delete business                |
| `/business/payments/`            | GET    | Yes           | Superuser   | List payments                  |
| `/business/payments/`            | POST   | Yes           | Superuser   | Create payment                 |
| `/business/payments/<id>/`       | GET    | Yes           | Superuser   | Get payment details            |
| `/business/payments/<id>/`       | PUT    | Yes           | Superuser   | Update payment (full)          |
| `/business/payments/<id>/`       | PATCH  | Yes           | Superuser   | Update payment (partial)       |
| `/business/payments/<id>/`       | DELETE | Yes           | Superuser   | Delete payment                 |
| `/clients/`                      | GET    | Yes           | Superuser   | List clients                   |
| `/clients/`                      | POST   | Yes           | Superuser   | Create client                  |
| `/clients/<id>/`                 | GET    | Yes           | Superuser   | Get client details             |
| `/clients/<id>/`                 | PUT    | Yes           | Superuser   | Update client (full)           |
| `/clients/<id>/`                 | PATCH  | Yes           | Superuser   | Update client (partial)        |
| `/clients/<id>/`                 | DELETE | Yes           | Superuser   | Delete client                  |

---

# Field Reference

## Business Model Fields

| Field                      | Type    | Required | Max Length | Default | Choices                                                                                                                     |
| -------------------------- | ------- | -------- | ---------- | ------- | --------------------------------------------------------------------------------------------------------------------------- |
| name_en                    | string  | Yes      | 255        | -       | -                                                                                                                           |
| name_ar                    | string  | Yes      | 255        | -       | -                                                                                                                           |
| legal_name_en              | string  | No       | 255        | ""      | -                                                                                                                           |
| legal_name_ar              | string  | No       | 255        | ""      | -                                                                                                                           |
| tax_number                 | string  | No       | 100        | ""      | -                                                                                                                           |
| commercial_register_number | string  | No       | 100        | ""      | -                                                                                                                           |
| domain_url                 | string  | No       | 255        | ""      | -                                                                                                                           |
| country                    | string  | No       | 100        | ""      | -                                                                                                                           |
| city                       | string  | No       | 100        | ""      | -                                                                                                                           |
| address                    | string  | No       | 255        | ""      | -                                                                                                                           |
| category                   | string  | No       | 50         | "other" | finance, healthcare, education, technology, retail, manufacturing, hospitality, transportation, real_estate, other          |
| max_admins                 | integer | No       | -          | 1       | -                                                                                                                           |

## BusinessAdmin Model Fields

| Field     | Type    | Required | Max Length | Default | Unique |
| --------- | ------- | -------- | ---------- | ------- | ------ |
| business  | integer | Yes      | -          | -       | No     |
| full_name | string  | Yes      | 255        | -       | No     |
| email     | string  | Yes      | 255        | -       | Yes    |
| password  | string  | Yes      | 255        | -       | No     |
| is_active | boolean | No       | -          | true    | No     |

## Client Model Fields

| Field       | Type    | Required | Max Length | Unique |
| ----------- | ------- | -------- | ---------- | ------ |
| business_id | integer | Yes      | -          | No     |
| name        | string  | Yes      | 255        | No     |
| email       | string  | No       | 255        | No     |
| phone       | string  | Yes      | 50         | No     |

## BusinessPayment Model Fields

| Field          | Type    | Required | Max Length | Default | Choices                         |
| -------------- | ------- | -------- | ---------- | ------- | ------------------------------- |
| business_id    | integer | Yes      | -          | -       | -                               |
| amount_paid    | integer | Yes      | -          | -       | -                               |
| payment_method | string  | Yes      | 20         | -       | credit_card, bank_transfer, cash |
| payment_date   | string  | No       | -          | now()   | -                               |
| note           | string  | No       | -          | ""      | -                               |

---

**all rights back to Bassanthossamxx**
