# CareConnect — Healthcare Appointment & Records API

An intermediate portfolio project built with **Python, FastAPI, MySQL and REST APIs**. It supports patient registration/login, doctor discovery, appointment booking, appointment status updates and access-controlled medical records.

> **Important:** This is an educational portfolio application, not a production-ready electronic health record (EHR), medical device or diagnostic system. Use synthetic data only. Do not store real patient information. A real deployment requires a security/privacy review, encryption strategy, audit logging, backups, consent workflows and compliance with applicable laws (including India's DPDP Act and relevant healthcare requirements).

## 1. Features

- Patient registration and JWT authentication.
- Doctor accounts and searchable doctor directory.
- Role-based authorization: patient, doctor, admin.
- Book appointments and prevent same-doctor/same-time collisions at application level.
- Patients can view/cancel their own appointments.
- Doctors can view their appointments and update appointment status.
- Doctors/admins can create medical records.
- Patients can view their own medical records.
- Doctors can view records only when a care relationship exists.
- Automatic interactive API docs at `/docs` and `/redoc`.

## 2. Technology stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| API | FastAPI |
| ORM | SQLAlchemy 2 |
| Database | MySQL 8 |
| Authentication | JWT (python-jose), bcrypt password hashing |
| Validation | Pydantic |
| Testing | Postman / Swagger UI |
| Server | Uvicorn |

## 3. Architecture

```text
Postman / Web / Mobile Client
          |
          | HTTPS + JSON + Bearer JWT
          v
     FastAPI Router
          |
   Authentication & RBAC
          |
      Pydantic Schemas
          |
    Service / ORM Layer
          |
      SQLAlchemy
          |
        MySQL
   users | appointments | medical_records
```

Request flow: client -> router -> token/role validation -> request schema validation -> SQLAlchemy query -> MySQL -> response schema -> JSON response.

## 4. Folder structure

```text
healthcare_api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   └── routes.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── appointment.py
│   │   └── medical_record.py
│   └── schemas/
│       ├── __init__.py
│       ├── user.py
│       ├── appointment.py
│       └── medical_record.py
├── sql/schema.sql
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. Ubuntu installation

Tested setup target: Ubuntu 22.04/24.04/26.04, Python 3.11 or newer, MySQL 8.

### Step 1 — Install packages

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip mysql-server git
sudo systemctl enable --now mysql
```

Check versions:

```bash
python3 --version
mysql --version
```

### Step 2 — Create MySQL database and user

```bash
sudo mysql
```

Run these SQL statements. Replace the password with a strong unique password:

```sql
CREATE DATABASE careconnect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'care_user'@'localhost' IDENTIFIED BY 'CHANGE_THIS_PASSWORD';
GRANT ALL PRIVILEGES ON careconnect.* TO 'care_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### Step 3 — Set up Python environment

```bash
cd healthcare_api
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4 — Configure environment

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Put the generated value in `SECRET_KEY`. Update `DATABASE_URL` in `.env` with the MySQL username/password you created. URL-encode special characters in the password.

Example:

```env
DATABASE_URL=mysql+pymysql://care_user:CHANGE_THIS_PASSWORD@127.0.0.1:3306/careconnect
SECRET_KEY=paste-your-generated-secret-here
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Step 5 — Run API

```bash
uvicorn app.main:app --reload
```

Open:
- API root: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health

Stop with `Ctrl+C`.

## 6. Database schema and relationships

### `users`
- `id` — primary key
- `full_name`, `email`, `phone`
- `password_hash` — never store plaintext passwords
- `role` — patient / doctor / admin
- `specialization` — doctor specialty
- `is_active`, `created_at`

### `appointments`
- `id` — primary key
- `patient_id` — FK -> users.id
- `doctor_id` — FK -> users.id
- `scheduled_at`, `reason`
- `status` — booked / confirmed / completed / cancelled
- `notes`, `created_at`

### `medical_records`
- `id` — primary key
- `patient_id` — FK -> users.id
- `doctor_id` — FK -> users.id
- `appointment_id` — optional FK -> appointments.id
- `diagnosis`, `prescription`, `clinical_notes`, `created_at`

Relationships:
- One patient can have many appointments.
- One doctor can have many appointments.
- One patient can have many medical records.
- A medical record can optionally refer to an appointment.

The SQL reference is in `sql/schema.sql`. The application creates tables from SQLAlchemy metadata for local learning. For a team/production workflow, add Alembic and manage schema changes through versioned migrations.

## 7. REST API endpoints

Base URL: `http://127.0.0.1:8000/api/v1`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Register patient |
| POST | `/auth/login` | Public | Get JWT token |
| GET | `/users/me` | Authenticated | Current profile |
| GET | `/doctors` | Public | List/search doctors |
| POST | `/appointments` | Patient | Book appointment |
| GET | `/appointments` | Authenticated | List own appointments |
| PATCH | `/appointments/{id}` | Owner / doctor / admin | Update status |
| POST | `/medical-records` | Doctor / admin | Create medical record |
| GET | `/medical-records/me` | Patient | View own records |
| GET | `/patients/{id}/medical-records` | Doctor / admin | View permitted patient records |

### Example request bodies

Register patient:

```json
{
  "full_name": "Aarav Sharma",
  "email": "aarav@example.com",
  "phone": "9876543210",
  "password": "StrongPass123"
}
```

Book appointment (send Bearer token):

```json
{
  "doctor_id": 2,
  "scheduled_at": "2027-01-20T10:30:00",
  "reason": "General consultation"
}
```

Update appointment:

```json
{
  "status": "confirmed",
  "notes": "Please arrive 10 minutes early"
}
```

Create medical record (doctor/admin token):

```json
{
  "patient_id": 1,
  "appointment_id": 1,
  "diagnosis": "Demo entry — not a real diagnosis",
  "prescription": "Demo prescription text",
  "clinical_notes": "Synthetic test data only"
}
```

## 8. Create demo doctor and admin accounts

Public registration intentionally creates patient accounts only. Create doctor/admin accounts manually for local testing. Generate a bcrypt hash using the project's security helper:

```bash
python -c "from app.core.security import hash_password; print(hash_password('DoctorPass123'))"
```

Copy the output hash, then run in MySQL:

```sql
USE careconnect;
INSERT INTO users (full_name, email, password_hash, role, specialization, is_active)
VALUES ('Dr Demo', 'doctor@example.com', '<PASTE_BCRYPT_HASH>', 'doctor', 'General Medicine', 1);

INSERT INTO users (full_name, email, password_hash, role, is_active)
VALUES ('Admin Demo', 'admin@example.com', '<PASTE_BCRYPT_HASH>', 'admin', 1);
```

Use only synthetic demo identities and passwords.

## 9. Test with Postman

Import `postman/CareConnect.postman_collection.json` into Postman for a starter collection. Set its collection variables and use the step-by-step sequence below; create/login a doctor separately after inserting the demo doctor account.

Create environment variables:
- `base_url` = `http://127.0.0.1:8000/api/v1`
- `patient_token`
- `doctor_token`
- `admin_token`
- `doctor_id`
- `patient_id`
- `appointment_id`

### Suggested test sequence

1. **Register patient** — POST `{{base_url}}/auth/register`; expect `201`.
2. **Login patient** — POST `{{base_url}}/auth/login`, Body -> `x-www-form-urlencoded`, fields `username=aarav@example.com`, `password=StrongPass123`; copy `access_token` to `patient_token`.
3. **List doctors** — GET `{{base_url}}/doctors`; expect `200`.
4. **Book appointment** — POST `{{base_url}}/appointments`; Authorization -> Bearer Token -> `{{patient_token}}`; use a future `scheduled_at` and a real returned doctor ID; expect `201`.
5. **List appointments** — GET `{{base_url}}/appointments` with patient token; expect only the patient's appointments.
6. **Login doctor** — use `doctor@example.com` and `DoctorPass123`; store token as `doctor_token`.
7. **Confirm appointment** — PATCH `{{base_url}}/appointments/{{appointment_id}}` with doctor token and `{"status":"confirmed","notes":"Confirmed"}`.
8. **Create medical record** — POST `{{base_url}}/medical-records` with doctor token and synthetic record data; expect `201`.
9. **View own records** — GET `{{base_url}}/medical-records/me` with patient token; expect `200`.
10. **Authorization check** — attempt to create a medical record using patient token; expect `403`.

Login uses OAuth2 form encoding (`username` is the email field), not JSON.

## 10. Common HTTP status codes

| Code | Meaning |
|---|---|
| 200 | Request succeeded |
| 201 | Resource created |
| 400 | Invalid business rule (e.g. past appointment) |
| 401 | Missing/invalid/expired token |
| 403 | Authenticated but not permitted |
| 404 | Resource not found |
| 409 | Duplicate email or appointment conflict |
| 422 | Request validation error |

## 11. Security and production improvements

This is a learning starter, not a production healthcare platform. Before any real patient deployment:
- Enforce HTTPS and secure secret management.
- Encrypt sensitive fields and backups; define key rotation.
- Add immutable audit logs for every read/write of patient data.
- Add consent, retention, deletion and access-revocation workflows.
- Add rate limiting, account lockout, password reset and email verification.
- Add robust doctor onboarding/admin provisioning; never expose role assignment publicly.
- Add Alembic migrations, automated tests, CI, monitoring and backups.
- Use timezone-aware timestamps consistently and store UTC.
- Strengthen appointment concurrency protection with database constraints/transactions and explicit slot management.
- Conduct a privacy/security assessment and obtain legal/compliance review before processing real health data.

## 12. Future enhancements

- Doctor availability and time-slot scheduling.
- Email/SMS appointment reminders using a notification provider API.
- Payment gateway integration for consultation fees.
- Upload reports to private object storage with signed URLs.
- Audit trail and analytics dashboard.
- Automated tests with pytest and test database.
- Docker Compose deployment.

## 13. GitHub

```bash
git init
git add .
git commit -m "Initial CareConnect healthcare API"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/healthcare-api.git
git push -u origin main
```

Never commit `.env`, secrets, access tokens, database dumps or real patient data.


## Phase 2
See [README_PHASE2.md](README_PHASE2.md) for Swagger/Postman testing, MySQL verification, Bootstrap frontend, pytest, GitHub and Docker Compose instructions.
