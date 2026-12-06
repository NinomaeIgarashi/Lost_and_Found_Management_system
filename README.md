# UA ASSUMPTIONFIND: A QR-Assisted Lost and Found Tracking and Verification Portal for the University of the Assumption

**Course & School:** C-PEITEL2B • University of the Assumption

UA ASSUMPTIONFIND is a web-based campus Lost & Found management, QR tracking, and ownership verification portal built for the University of the Assumption. Students and staff can report lost or found items, generate scannable QR tracking passes (`UA-LF-XXXX`), submit ownership claims (`CLM-XXXX`), review and approve claims, and interact with live filtering and REST API endpoints.

---

## Tech Stack

- **Backend:** Python 3, Django 5 (`Django>=5.0`), Pillow
- **Database:** SQLite (`db.sqlite3`)
- **Frontend UI:** Bootstrap 5 (CDN), Bootstrap Icons (CDN), Inter typography, lightweight CSS micro-animations
- **Client-Side Interactivity:** Vanilla JavaScript Fetch API (`fetch()`)
- **QR Code Generation:** `qrcodejs` (CDN)

---

## Key Features

- **User Authentication:** Registration, login, logout, session management, and dismissible Bootstrap flash alerts.
- **Dashboard Analytics:** Live KPI cards showing Total Items, Unclaimed Items, Pending Claims, and Returned Items, plus quick actions and recent reports.
- **Full Item CRUD:** Report lost/found items (with optional photo upload), browse with live Fetch API search & filters, view details, edit, and delete (owner/staff restricted).
- **QR Tracking & Claim Pass:** Auto-generated sequential codes (`UA-LF-0001`, `CLM-0001`) rendered as scannable QR codes on item detail pages.
- **Ownership Verification & Claim Review:** Students submit proof of ownership against a verification hint; staff or item reporters can approve (automatically marking the item `RETURNED` and issuing an Approved Claim Pass QR) or reject claims.
- **JSON REST API:** Standards-compliant endpoints for Postman testing supporting both Session Authentication and HTTP Basic Auth.

---

## Installation & Run Guide

### 1. Clone or Open the Project Directory

```bash
cd UA_ASSUMPTIONFIND
```

### 2. (Optional) Create and Activate a Virtual Environment

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py migrate
```

### 5. Seed Initial Demo Data

Populates demo accounts, 5 item categories, and 6 sample University of the Assumption Lost & Found items:

```bash
python manage.py seed_data
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

Open your browser and visit `http://127.0.0.1:8000/`.

---

## Demo Login Accounts

| Role | Username | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Admin / Staff** | `admin` | `admin123` | Full portal access, Django Admin (`/admin/`), edit/delete any item, approve/reject claims |
| **Student** | `student1` | `student123` | Browse items, report items, edit/delete own items, submit ownership claims |

---

## Web Routes

| URL | Method(s) | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | Yes | Dashboard with KPI cards, quick actions, and recent items |
| `/login/` | `GET`, `POST` | No | User sign-in page |
| `/register/` | `GET`, `POST` | No | New account registration |
| `/logout/` | `POST` | Yes | Sign out and redirect to `/login/` |
| `/items/` | `GET` | Yes | Browse all items with live Fetch API search, filters, and async "Mark Returned" |
| `/items/create/` | `GET`, `POST` | Yes | Report a new lost or found item (supports image uploads) |
| `/items/<id>/` | `GET`, `POST` | Yes | Item details, QR tracking pass, approved claim QR pass, and claim submission |
| `/items/<id>/edit/` | `GET`, `POST` | Owner / Staff | Edit an existing item |
| `/items/<id>/delete/` | `GET`, `POST` | Owner / Staff | Confirm and permanently delete an item |
| `/claims/<id>/status/` | `POST` | Reporter / Staff | Approve (`APPROVED` → marks item `RETURNED`) or Reject (`REJECTED`) a claim |
| `/admin/` | `GET`, `POST` | Staff | Django administration interface |

---

## JSON REST API Documentation (Postman Guide)

Base URL: `http://127.0.0.1:8000`

### Authentication

- `GET` endpoints are readable without credentials.
- `POST`, `PATCH`, and `DELETE` endpoints require authentication via either:
  - **HTTP Basic Auth** (recommended in Postman: *Authorization → Basic Auth* using `admin` / `admin123` or `student1` / `student123`), or
  - **Active Django Session Cookie** (used automatically by the browser Fetch API).
- Unauthenticated write requests return `401 Unauthorized`.

### Endpoints Summary

| Endpoint | Method | Auth | Status Codes | Description |
| :--- | :--- | :--- | :--- | :--- |
| `/api/items/` | `GET` | Optional | `200` | List all items; supports `?q=`, `?status=`, `?category=`, `?report_type=` |
| `/api/items/` | `POST` | Required | `201`, `400`, `401` | Create a new Lost & Found item |
| `/api/items/<id>/` | `GET` | Optional | `200`, `404` | Retrieve a single item by ID |
| `/api/items/<id>/` | `PATCH` / `POST` | Required | `200`, `400`, `401`, `404` | Update item status or fields |
| `/api/items/<id>/` | `DELETE` | Owner / Staff | `200`, `401`, `403`, `404` | Permanently delete an item |

---

### Sample Postman Requests & Responses

#### 1. List & Filter Items — `GET /api/items/?q=Library&status=UNCLAIMED`

**Response (`200 OK`):**

```json
{
  "count": 1,
  "items": [
    {
      "id": 1,
      "tracking_code": "UA-LF-0001",
      "title": "Wireless Earbuds in White Charging Case",
      "category_id": 1,
      "category_name": "Electronics",
      "report_type": "FOUND",
      "report_type_display": "Found Item",
      "status": "UNCLAIMED",
      "status_display": "Unclaimed",
      "location": "UA Library",
      "date_reported": "2026-12-01",
      "description": "Found left on a study table near the 2nd floor reference section of the UA Library.",
      "verification_hint": "Describe the protective silicone case color or engraving on the lid.",
      "image_url": null,
      "reported_by": "admin",
      "reported_by_id": 1,
      "can_manage": false,
      "detail_url": "/items/1/",
      "created_at": "2026-12-06T03:05:10.123456+00:00",
      "updated_at": "2026-12-06T03:05:10.123456+00:00"
    }
  ]
}
```

#### 2. Create an Item — `POST /api/items/`

- **Authorization:** Basic Auth (`student1` / `student123` or `admin` / `admin123`)
- **Headers:** `Content-Type: application/json`

**Request Body:**

```json
{
  "title": "Silver USB-C Flash Drive",
  "category_id": 1,
  "report_type": "FOUND",
  "location": "Building A",
  "date_reported": "2026-12-06",
  "description": "Found plugged into a desktop workstation in Computer Lab 2, Building A.",
  "verification_hint": "State the storage capacity and folder names stored on the drive."
}
```

**Response (`201 Created`):**

```json
{
  "id": 7,
  "tracking_code": "UA-LF-0007",
  "title": "Silver USB-C Flash Drive",
  "category_id": 1,
  "category_name": "Electronics",
  "report_type": "FOUND",
  "report_type_display": "Found Item",
  "status": "UNCLAIMED",
  "status_display": "Unclaimed",
  "location": "Building A",
  "date_reported": "2026-12-06",
  "description": "Found plugged into a desktop workstation in Computer Lab 2, Building A.",
  "verification_hint": "State the storage capacity and folder names stored on the drive.",
  "image_url": null,
  "reported_by": "student1",
  "reported_by_id": 2,
  "can_manage": true,
  "detail_url": "/items/7/",
  "created_at": "2026-12-06T03:30:00.000000+00:00",
  "updated_at": "2026-12-06T03:30:00.000000+00:00"
}
```

#### 3. Update Item Status — `PATCH /api/items/7/`

- **Authorization:** Basic Auth (`admin` / `admin123` or `student1` / `student123`)
- **Headers:** `Content-Type: application/json`

**Request Body:**

```json
{
  "status": "RETURNED"
}
```

**Response (`200 OK`):** Returns the updated item JSON with `"status": "RETURNED"` and `"status_display": "Returned"`.

#### 4. Delete an Item — `DELETE /api/items/7/`

- **Authorization:** Basic Auth (item owner or `admin` / `admin123`; unauthorized users receive `403 Forbidden`)

**Response (`200 OK`):**

```json
{
  "message": "Item deleted"
}
```

---

## Running Automated Tests

```bash
python manage.py check
python manage.py test portal -v 2
```

