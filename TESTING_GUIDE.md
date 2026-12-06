# UA ASSUMPTIONFIND — Selenium IDE & Postman Testing Guide

**Course & School:** C-PEITEL2B • University of the Assumption  
**Base URL:** `http://127.0.0.1:8000`

This guide provides exact step-by-step instructions, Selenium IDE command tables, Postman payloads, expected results, and screenshot checkpoints so the entire team can execute all 9 required tests cleanly without errors.

---

## Prerequisites (Run Before Testing)

1. Open a terminal in the `UA_ASSUMPTIONFIND` project folder and ensure the database is migrated and seeded:
   ```bash
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```
2. Confirm the Django server is running at `http://127.0.0.1:8000/`.
3. Keep these demo credentials ready:
   - **Admin:** `admin` / `admin123`
   - **Student:** `student1` / `student123`
4. Open **Selenium IDE** (Chrome/Edge extension) and create a new project named `UA_ASSUMPTIONFIND_Tests` with **Playback Base URL** set to `http://127.0.0.1:8000`.

> **Tip for Clean Screenshots:** Run Selenium IDE tests in order (`Test 1` → `Test 5`) so Test 4 and Test 5 act on the record created in Test 2, leaving your seeded items intact.

---

## Part 1: Selenium IDE Browser Tests (Tests 1–5)

### Test 1: User Login & Logout

**Goal:** Verify an admin user can sign in with valid credentials, reach the Dashboard, and sign out cleanly.

#### Selenium IDE Steps

| # | Command | Target | Value |
| :-: | :--- | :--- | :--- |
| 1 | `open` | `/login/` | |
| 2 | `type` | `id=id_username` | `admin` |
| 3 | `type` | `id=id_password` | `admin123` |
| 4 | `click` | `id=btn-login` | |
| 5 | `waitForElementPresent` | `id=btn-logout` | `5000` |
| 6 | `assertText` | `css=.alert-success` | `Welcome back, admin!` |
| 7 | `click` | `id=btn-logout` | |
| 8 | `waitForElementPresent` | `id=btn-login` | `5000` |
| 9 | `assertText` | `css=.alert-success` | `You have been signed out.` |

#### Expected Result & Screenshot Checklist
- Redirects to `/` (Dashboard) after clicking `#btn-login`, showing the green `Welcome back, admin!` alert and navbar username `admin`.
- Redirects to `/login/` after clicking `#btn-logout`, showing `You have been signed out.`.
- **Screenshot:** Capture Selenium IDE green test log + browser showing the login/logout flash alert.

---

### Test 2: Adding a New Record (Create `LostFoundItem`)

**Goal:** Log in as `admin`, navigate via `#nav-create-item`, create a new Lost & Found item, and confirm it saves with an auto-generated `UA-LF-XXXX` tracking code.

#### Selenium IDE Steps

| # | Command | Target | Value |
| :-: | :--- | :--- | :--- |
| 1 | `open` | `/login/` | |
| 2 | `type` | `id=id_username` | `admin` |
| 3 | `type` | `id=id_password` | `admin123` |
| 4 | `click` | `id=btn-login` | |
| 5 | `waitForElementPresent` | `id=nav-create-item` | `5000` |
| 6 | `click` | `id=nav-create-item` | |
| 7 | `waitForElementPresent` | `id=btn-save-item` | `5000` |
| 8 | `type` | `id=id_title` | `Selenium Test Laptop Charger` |
| 9 | `select` | `id=id_category` | `label=Electronics` |
| 10 | `select` | `id=id_report_type` | `label=Found Item` |
| 11 | `select` | `id=id_status` | `label=Unclaimed` |
| 12 | `type` | `id=id_location` | `UA Library` |
| 13 | `type` | `id=id_description` | `65W USB-C charger found on the 2nd floor study table during testing.` |
| 14 | `type` | `id=id_verification_hint` | `State the brand printed on the power brick.` |
| 15 | `click` | `id=btn-save-item` | |
| 16 | `waitForElementPresent` | `id=item-qrcode` | `5000` |
| 17 | `assertText` | `css=h1` | `Selenium Test Laptop Charger` |
| 18 | `assertElementPresent` | `css=.alert-success` | |

> **Note on Date Field (`#id_date_reported`):** The form automatically pre-fills today's date (`YYYY-MM-DD`), so you do not need to overwrite `#id_date_reported`. If you prefer to set it manually, use any date on or before today (future dates are rejected by server-side validation).

#### Expected Result & Screenshot Checklist
- Redirects to `/items/<id>/` with a green flash message confirming creation and an auto-generated tracking code (`UA-LF-0007` or next sequence).
- **Screenshot:** Capture the item detail page showing the newly created title, `UA-LF-XXXX` code, success banner, and Selenium IDE green log.

---

### Test 3: Viewing Existing Records (Dashboard, Browse List & Detail QR Code)

**Goal:** Verify existing records load properly on the Dashboard (`/`), Browse Items page (`/items/`), and Item Detail page (`/items/<id>/`) with a rendered scannable QR code (`#item-qrcode`).

#### Selenium IDE Steps

| # | Command | Target | Value |
| :-: | :--- | :--- | :--- |
| 1 | `open` | `/` | |
| 2 | `assertElementPresent` | `css=.kpi-border-navy` | |
| 3 | `assertElementPresent` | `css=table tbody tr` | |
| 4 | `open` | `/items/` | |
| 5 | `waitForElementPresent` | `id=search-input` | `5000` |
| 6 | `type` | `id=search-input` | `Selenium Test Laptop Charger` |
| 7 | `pause` | `600` | |
| 8 | `assertElementPresent` | `linkText=Selenium Test Laptop Charger` | |
| 9 | `click` | `linkText=Selenium Test Laptop Charger` | |
| 10 | `waitForElementPresent` | `id=item-qrcode` | `5000` |
| 11 | `assertElementPresent` | `css=#item-qrcode canvas, #item-qrcode img` | |
| 12 | `assertElementPresent` | `id=btn-edit-item` | |
| 13 | `assertElementPresent` | `id=btn-delete-item` | |

> **Note:** If you run Test 3 independently without running Test 2 first, sign in first (Steps 1–4 of Test 1) and search for a seeded item such as `Wireless Earbuds in White Charging Case`.

#### Expected Result & Screenshot Checklist
- Dashboard displays the 4 KPI cards and recent items table.
- Live Fetch API search on `/items/` narrows results to the target item without page reload.
- Item Detail page renders the scannable QR code inside `#item-qrcode`.
- **Screenshot:** Capture both `/items/` live filtered view and `/items/<id>/` showing the visible QR Tracking Pass card.

---

### Test 4: Updating a Record (Edit `LostFoundItem`)

**Goal:** Open the item created in Test 2, click `#btn-edit-item`, update its title and status, save via `#btn-save-item`, and verify the changes persist.

#### Selenium IDE Steps

*(Assumes you are logged in as `admin` from Tests 2–3. If running standalone, log in first.)*

| # | Command | Target | Value |
| :-: | :--- | :--- | :--- |
| 1 | `open` | `/items/` | |
| 2 | `waitForElementPresent` | `id=search-input` | `5000` |
| 3 | `type` | `id=search-input` | `Selenium Test Laptop Charger` |
| 4 | `pause` | `600` | |
| 5 | `click` | `linkText=Selenium Test Laptop Charger` | |
| 6 | `waitForElementPresent` | `id=btn-edit-item` | `5000` |
| 7 | `click` | `id=btn-edit-item` | |
| 8 | `waitForElementPresent` | `id=btn-save-item` | `5000` |
| 9 | `type` | `id=id_title` | `Selenium Test Laptop Charger (Updated)` |
| 10 | `select` | `id=id_status` | `label=Claim Pending` |
| 11 | `click` | `id=btn-save-item` | |
| 12 | `waitForElementPresent` | `id=item-qrcode` | `5000` |
| 13 | `assertText` | `css=h1` | `Selenium Test Laptop Charger (Updated)` |
| 14 | `assertElementPresent` | `css=.alert-success` | |

#### Expected Result & Screenshot Checklist
- Redirects back to `/items/<id>/` with the updated title `Selenium Test Laptop Charger (Updated)`, yellow `Claim Pending` badge, and green update confirmation alert.
- **Screenshot:** Capture the updated item detail page alongside the Selenium IDE passing log.

---

### Test 5: Deleting a Record (Delete `LostFoundItem`)

**Goal:** Open the updated test item, click `#btn-delete-item`, confirm permanent deletion via `#btn-confirm-delete`, and verify redirection to `/items/` with a success alert.

#### Selenium IDE Steps

*(Assumes you are logged in as `admin`.)*

| # | Command | Target | Value |
| :-: | :--- | :--- | :--- |
| 1 | `open` | `/items/` | |
| 2 | `waitForElementPresent` | `id=search-input` | `5000` |
| 3 | `type` | `id=search-input` | `Selenium Test Laptop Charger (Updated)` |
| 4 | `pause` | `600` | |
| 5 | `click` | `linkText=Selenium Test Laptop Charger (Updated)` | |
| 6 | `waitForElementPresent` | `id=btn-delete-item` | `5000` |
| 7 | `click` | `id=btn-delete-item` | |
| 8 | `waitForElementPresent` | `id=btn-confirm-delete` | `5000` |
| 9 | `click` | `id=btn-confirm-delete` | |
| 10 | `waitForElementPresent` | `id=search-input` | `5000` |
| 11 | `assertElementPresent` | `css=.alert-success` | |

#### Expected Result & Screenshot Checklist
- Confirmation page displays item details and the red **Delete Permanently** (`#btn-confirm-delete`) button.
- After confirming, redirects to `/items/` with `Item "Selenium Test Laptop Charger (Updated)" (UA-LF-XXXX) has been permanently deleted.` and the item no longer appears in the list.
- **Screenshot:** Capture the delete confirmation page (optional) and the final `/items/` page showing the green deletion alert + Selenium IDE green pass log.

---

## Part 2: Postman JSON REST API Tests (Tests 6–9)

Open **Postman** and create a new Collection named `UA ASSUMPTIONFIND API`. Ensure the Django server is running at `http://127.0.0.1:8000`.

---

### Test 6: List All Items (`GET`)

- **Method:** `GET`
- **URL:** `http://127.0.0.1:8000/api/items/`
- **Authorization:** `No Auth`
- **Optional Filter Check:** You can also try `http://127.0.0.1:8000/api/items/?q=Library&status=UNCLAIMED`

#### Expected Response
- **HTTP Status:** `200 OK`
- **Body (JSON):**
  ```json
  {
    "count": 6,
    "items": [
      {
        "id": 6,
        "tracking_code": "UA-LF-0006",
        "title": "Dark Blue Canvas Backpack",
        "category_id": 3,
        "category_name": "Bags & Wallets",
        "report_type": "LOST",
        "report_type_display": "Lost Item",
        "status": "UNCLAIMED",
        "status_display": "Unclaimed",
        "location": "UA Library",
        "date_reported": "2026-12-06",
        "description": "Left briefly near the bag deposit counter at the UA Library entrance.",
        "verification_hint": "Describe the keychain attached to the front zipper pocket and books inside.",
        "image_url": null,
        "reported_by": "student1",
        "reported_by_id": 2,
        "can_manage": false,
        "detail_url": "/items/6/"
      }
    ]
  }
  ```
- **Screenshot:** Capture Postman showing `GET`, `200 OK` badge, and the JSON list response.

---

### Test 7: Create Item Without Authentication (`POST` → `401 Unauthorized`)

- **Method:** `POST`
- **URL:** `http://127.0.0.1:8000/api/items/`
- **Authorization:** `No Auth` *(Important: make sure no Basic Auth or Cookie header is sent)*
- **Headers:** `Content-Type: application/json`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "title": "Unauthorized Test Item",
    "category_id": 1,
    "report_type": "FOUND",
    "location": "Building A",
    "date_reported": "2025-10-15",
    "description": "Testing unauthenticated POST rejection."
  }
  ```

#### Expected Response
- **HTTP Status:** `401 Unauthorized`
- **Body (JSON):**
  ```json
  {
    "error": "Authentication credentials were not provided or are invalid."
  }
  ```
- **Screenshot:** Capture Postman showing `POST`, `No Auth`, `401 Unauthorized` badge, and the JSON error body.

---

### Test 8: Create Item With Basic Auth (`POST` → `201 Created`)

- **Method:** `POST`
- **URL:** `http://127.0.0.1:8000/api/items/`
- **Authorization:**
  - Type: **Basic Auth**
  - Username: `admin`
  - Password: `admin123`
- **Headers:** `Content-Type: application/json`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "title": "Postman Verified Scientific Calculator",
    "category_id": 5,
    "report_type": "FOUND",
    "location": "Archdiocesan Chapel",
    "date_reported": "2025-10-15",
    "description": "Found on the front bench after morning Mass during Postman API verification.",
    "verification_hint": "Name the sticker placed on the back of the calculator."
  }
  ```
  *(Any `YYYY-MM-DD` date on or before today is valid. `category_id` values from `seed_data`: `1` = Electronics, `2` = ID & Cards, `3` = Bags & Wallets, `4` = Tumblers & Accessories, `5` = Books & School Supplies.)*

#### Expected Response
- **HTTP Status:** `201 Created`
- **Body (JSON):**
  ```json
  {
    "id": 7,
    "tracking_code": "UA-LF-0007",
    "title": "Postman Verified Scientific Calculator",
    "category_id": 5,
    "category_name": "Books & School Supplies",
    "report_type": "FOUND",
    "report_type_display": "Found Item",
    "status": "UNCLAIMED",
    "status_display": "Unclaimed",
    "location": "Archdiocesan Chapel",
    "date_reported": "2025-10-15",
    "description": "Found on the front bench after morning Mass during Postman API verification.",
    "verification_hint": "Name the sticker placed on the back of the calculator.",
    "image_url": null,
    "reported_by": "admin",
    "reported_by_id": 1,
    "can_manage": true,
    "detail_url": "/items/7/"
  }
  ```
- **Note the returned `"id"` value** (e.g., `7`) — you will use it in Test 9.
- **Screenshot:** Capture Postman showing `POST`, `201 Created` badge, and the newly created item JSON including `id` and `tracking_code`.

---

### Test 9: Delete Item With Basic Auth (`DELETE` → `200 OK`)

- **Method:** `DELETE`
- **URL:** `http://127.0.0.1:8000/api/items/<id>/` *(replace `<id>` with the `"id"` returned in Test 8, e.g. `http://127.0.0.1:8000/api/items/7/`)*
- **Authorization:**
  - Type: **Basic Auth**
  - Username: `admin`
  - Password: `admin123`
- **Body:** None

#### Expected Response
- **HTTP Status:** `200 OK`
- **Body (JSON):**
  ```json
  {
    "message": "Item deleted"
  }
  ```
- *(Optional Bonus Check: Sending `GET http://127.0.0.1:8000/api/items/<id>/` afterwards returns `404 Not Found` with `{"error": "Item not found."}`.)*
- **Screenshot:** Capture Postman showing `DELETE`, `200 OK` badge, and `{"message": "Item deleted"}`.

---

## Quick Troubleshooting

| Symptom | Cause & Fix |
| :--- | :--- |
| Postman Test 7 returns `201` instead of `401` | Postman is still sending a saved `sessionid` cookie from an earlier request. Click **Cookies** (under Send in Postman) and clear `127.0.0.1` cookies, then re-run Test 7 with `No Auth`. |
| Postman Test 8 returns `400 Bad Request` (`date_reported`) | Ensure `"date_reported"` uses `YYYY-MM-DD` format and is not a future date relative to your PC clock. |
| Postman Test 9 returns `403 Forbidden` | You authenticated as a non-staff user (`student1`) trying to delete an item created by `admin`. Switch Basic Auth to `admin` / `admin123` (or delete an item created by `student1`). |
| Selenium IDE cannot find `#id_username` on Test 1 | You are already logged in on that browser profile. Log out first or start Test 1 in an incognito/fresh session. |

