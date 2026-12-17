# UnityGig — Cooperative Gig Services Platform

**Local Services. Fair Opportunities. Stronger Communities.**

UnityGig is a full-stack community-powered cooperative gig services platform connecting local households with verified service workers. Built with **HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js, Leaflet (OpenStreetMap)** on the frontend, **Python + Flask REST API + JWT + Bcrypt** on the backend, and **MySQL 8.0** for persistent relational storage.

---

## Key Differentiating Features

1. **Community Task Pooling (`community-pooling.html`)**: Groups nearby household service requests into shared neighborhood pools, splitting travel overhead and lowering per-household costs while preventing duplicate joins and enforcing minimum participant thresholds before finalization.
2. **FairPay — Transparent Worker Earnings (`earnings.html`)**: Displays exact gross charge, configurable cooperative platform fee (default 5%), and net worker earnings (95%) for every transaction (e.g., ₹1,000 service → ₹50 fee → ₹950 worker earnings).
3. **SmartSkill Matching Engine (`backend/services/matching_service.py`)**: Weighted rule-based ranking across category match (30%), required skill (25%), verification status (15%), availability (10%), Haversine proximity (10%), customer rating (5%), and experience (5%).
4. **SkillUp Training (`skill-development.html`)**: Worker course enrollment, progress tracking, and digital certification badges.

---

## Project Structure

```text
UnityGig/
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── forgot-password.html
│   ├── customer-dashboard.html
│   ├── worker-dashboard.html
│   ├── admin-dashboard.html
│   ├── services.html
│   ├── worker-profile.html
│   ├── booking.html
│   ├── community-pooling.html
│   ├── earnings.html
│   ├── skill-development.html
│   ├── config/api.js
│   └── assets/
│       ├── css/styles.css
│       ├── js/common.js
│       └── images/logo.svg
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── routes/
│   ├── models/
│   ├── services/
│   └── utils/
├── database/
│   ├── schema.sql
│   ├── stored_procedures.sql
│   └── sample_data.sql
├── .gitignore
└── README.md
```

---

## Setup Instructions (Windows / VS Code)

### 1. Database Setup (MySQL 8.0)

Open MySQL Workbench or PowerShell using `mysql.exe` and run the three SQL scripts in order:

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\schema.sql
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\stored_procedures.sql
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\sample_data.sql
```

### 2. Backend Setup (Flask)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Update `backend\.env` (copied from `backend\.env.example`) with your MySQL credentials (`DB_USER`, `DB_PASSWORD`, `DB_NAME=unitygig_db`).

Start the Flask API server:

```powershell
python app.py
```

The API will run at `http://127.0.0.1:5000` (`GET /api/health` returns `{"status": "ok"}`).

### 3. Frontend Startup

Open another terminal in `frontend/` and serve it with Python's built-in HTTP server (or VS Code Live Server):

```powershell
cd frontend
python -m http.server 5500
```

Then open `http://127.0.0.1:5500/index.html` in your browser.

---

## Demo Accounts (Development Only)

All seeded accounts use the password: **`UnityGig@2026`** (stored as bcrypt hashes in `unitygig_db.users`).

| Role | Email | Notes |
| --- | --- | --- |
| **Customer** | `meera.customer@unitygig.org` | Indiranagar customer with active & completed bookings |
| **Service Worker** | `ramesh.worker@unitygig.org` | Verified master plumber |
| **Pending Worker** | `deepak.worker@unitygig.org` | Pending admin verification |
| **Admin** | `admin@unitygig.org` | Full cooperative control center |

---

## Core REST API Endpoints

- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/profile`, `PUT /api/auth/profile`, `POST /api/auth/forgot-password`
- **Services**: `GET /api/services`, `GET /api/services/<id>`, `POST /api/services`, `PUT /api/services/<id>`, `DELETE /api/services/<id>`, `GET /api/services/stats/public`
- **Workers**: `GET /api/workers` (`?smart_match=1`), `GET /api/workers/<id>`, `PUT /api/workers/profile`, `GET /api/workers/requests`, `GET /api/workers/dashboard`
- **Bookings**: `POST /api/bookings`, `GET /api/bookings`, `GET /api/bookings/<id>`, `PUT /api/bookings/<id>/status`
- **Community Pooling**: `GET /api/pools`, `POST /api/pools`, `POST /api/pools/<id>/join`, `POST /api/pools/<id>/leave`, `POST /api/pools/<id>/finalize`
- **FairPay Earnings**: `GET /api/earnings`, `GET /api/earnings/history`, `POST /api/earnings/pay/<booking_id>`
- **Reviews**: `POST /api/reviews`, `GET /api/reviews/worker/<worker_id>`, `GET /api/reviews/featured`
- **SkillUp Training**: `GET /api/training/courses`, `POST /api/training/courses`, `POST /api/training/enroll/<course_id>`, `PUT /api/training/progress/<course_id>`
- **Notifications**: `GET /api/notifications`, `PUT /api/notifications/<id>/read`, `PUT /api/notifications/read-all`
- **Admin**: `GET /api/admin/dashboard`, `GET /api/admin/users`, `PUT /api/admin/users/<id>/toggle-active`, `GET /api/admin/workers`, `PUT /api/admin/workers/<id>/verify`, `GET /api/admin/bookings`, `GET /api/admin/complaints`, `PUT /api/admin/complaints/<id>`, `POST /api/admin/votes`, `PUT /api/admin/settings/commission`
