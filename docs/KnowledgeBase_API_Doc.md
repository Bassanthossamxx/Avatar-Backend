

# Knowledge Module — API Documentation
```
Base URL/api/dashboard/knowledge/
```
Version: 1.0
Audience: Frontend Developers, AI Engineers
Authentication: JWT (Superuser Only)
Base URL: `/api/dashboard/knowledge/`

---

# Authentication Requirements

All endpoints require:

```
Authorization: Bearer <token>
Permissions: IsAuthenticated + IsSuperUser
```

If the user is not a superuser:

### 403 Forbidden

```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

# 1. Question Templates (GLOBAL)

Templates define what information each business must answer.
They are created and edited only from Django Admin.
The API provides read-only access.

---

## GET /api/dashboard/knowledge/questions/

Retrieve all question templates.

### Query Params

| Param      | Type    | Optional | Description                    |
| ---------- | ------- | -------- | ------------------------------ |
| input_type | string  | Yes      | `text`, `textarea`, `boolean`  |
| required   | boolean | Yes      | Filter by required questions   |
| search     | string  | Yes      | Search by label_en or label_ar |
| ordering   | string  | Yes      | `order_index`, `created_at`    |

### Example Request

```
GET /api/dashboard/knowledge/questions/?required=true
```

### Example Response

```json
[
  {
    "id": 1,
    "input_type": "text",
    "required": true,
    "label_en": "Describe your business services",
    "label_ar": "صف خدمات نشاطك",
    "order_index": 1,
    "created_at": "2025-02-08T12:00:00Z"
  }
]
```

---

## GET /api/dashboard/knowledge/questions/<id>/

Retrieve a single question template.

---

# 2. Question Answers (Per Business)

Used to save and manage answers for each business.
Supports both bulk submission and individual retrieval.

---

## GET /api/dashboard/knowledge/answers/

Retrieve answers for all businesses or filtered.

### Query Params

| Param    | Type   | Optional | Description               |
| -------- | ------ | -------- | ------------------------- |
| business | int    | Yes      | Filter by business        |
| question | int    | Yes      | Filter by question ID     |
| search   | string | Yes      | Search inside answer_text |

### Example Request

```
GET /api/dashboard/knowledge/answers/?business=10
```

### Example Response

```json
[
  {
    "id": 41,
    "business": 10,
    "question": 3,
    "answer_text": "We provide dental and cosmetic services.",
    "answer_boolean": null,
    "created_at": "2025-02-12T14:33:00Z"
  }
]
```

---

## POST /api/dashboard/knowledge/answers/

Bulk submission of answers.

### Required Format

Always send as a list, even if submitting one answer.

### Example Request (Bulk)

```json
{
  "business": 1,
  "answers": [
    { "question": 1, "answer_text": "We provide IT solutions." },
    { "question": 2, "answer_boolean": true }
  ]
}
```

### Example Success Response

```json
[
  {
    "id": 88,
    "business": 1,
    "question": 1,
    "answer_text": "We provide IT solutions.",
    "answer_boolean": null,
    "created_at": "2025-02-13T12:01:11Z"
  },
  {
    "id": 89,
    "business": 1,
    "question": 2,
    "answer_text": "",
    "answer_boolean": true,
    "created_at": "2025-02-13T12:01:11Z"
  }
]
```

### Error: Missing required fields

```json
{
  "missing_required": [2, 3]
}
```

### Error: Wrong type

```json
{
  "question_2": "answer_boolean is required"
}
```

---

## PATCH /api/dashboard/knowledge/answers/<id>/

Update a single answer.

### Example Request

```json
{
  "answer_text": "Updated answer text."
}
```

---

## DELETE /api/dashboard/knowledge/answers/<id>/

Delete a single answer.

### Response

```json
{
  "detail": "Deleted successfully."
}
```

---

# 3. Knowledge Documents (File Uploads)

Supports uploading single or multiple files.
Each uploaded file becomes its own document record.
Status is always `ready`, unless failed to save.

---

## POST /api/dashboard/knowledge/documents/

Upload one or many documents.

### Request Type

`multipart/form-data`

### Fields

| Field    | Type        | Required | Description           |
| -------- | ----------- | -------- | --------------------- |
| business | integer     | Yes      | ID of the business    |
| files    | multipart[] | Yes      | One or more files     |
| title    | string      | No       | Defaults to file name |

### Example Form-Data Upload

```
business: 10
files: <file1.pdf>
files: <file2.docx>
files: <file3.txt>
```

### Example Response

```json
[
  {
    "id": 22,
    "business": 10,
    "title": "contract.pdf",
    "file": "/media/knowledge_documents/2025/02/08/contract.pdf",
    "file_type": "pdf",
    "file_size_bytes": 229992,
    "status": "ready",
    "created_at": "2025-02-08T17:22:11Z"
  },
  {
    "id": 23,
    "business": 10,
    "title": "terms.docx",
    "file": "/media/knowledge_documents/2025/02/08/terms.docx",
    "file_type": "docx",
    "file_size_bytes": 103204,
    "status": "ready",
    "created_at": "2025-02-08T17:22:11Z"
  }
]
```

### Error: business missing

```json
{
  "error": "business field is required"
}
```

### Error: no files

```json
{
  "error": "No files uploaded. Use 'files' list field."
}
```

---

## GET /api/dashboard/knowledge/documents/

Retrieve all uploaded documents or filter by business.

### Query Params

| Param    | Type   | Optional | Description           |
| -------- | ------ | -------- | --------------------- |
| business | int    | Yes      | Filter by business ID |
| status   | string | Yes      | `ready` or `error`    |
| search   | string | Yes      | Search by title       |

### Example Response

```json
[
  {
    "id": 22,
    "business": 10,
    "title": "contract.pdf",
    "file": "/media/knowledge_documents/.../contract.pdf",
    "file_type": "pdf",
    "file_size_bytes": 229992,
    "status": "ready",
    "created_at": "2025-02-08T17:22:11Z"
  }
]
```

---

## GET /api/dashboard/knowledge/documents/<id>/

Retrieve a single document.

---

## PATCH /api/dashboard/knowledge/documents/<id>/

Editable fields:

| Field     | Type   |
| --------- | ------ |
| title     | string |
| file_type | string |

### Example Request

```json
{
  "title": "Updated File Title"
}
```

---

## DELETE /api/dashboard/knowledge/documents/<id>/

Deletes:

1. The database row
2. The physical file from disk

### Response

```json
{
  "detail": "Document deleted successfully."
}
```

---

# Rules Summary (Frontend)

### Question Templates

* Always fetch templates before rendering the UI.
* input_type defines the field:

    * text → text input
    * textarea → long input
    * boolean → switch/checkbox

### Question Answers

* Must match template type.
* Required templates must be provided.
* Boolean questions must submit true or false.

### Knowledge Documents

* Upload uses multipart fields.
* Supports multiple files in one request.
* Status is always ready unless save fails.

---

# Notes for AI Engineers

### 1. Get documents ready for embedding

```
GET /api/dashboard/knowledge/documents/?business=<id>&status=ready
```

### 2. Download files directly from returned URLs.

### 3. Fetch all business answers

```
GET /api/dashboard/knowledge/answers/?business=<id>
```

### 4. Combine:

* Answers
* Documents content (handled by AI extraction service)

No extraction is performed by the backend.

---