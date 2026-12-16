.# CareConnect — Healthcare Appointment & Records Management System

> **Portfolio project:** Python · FastAPI · MySQL · SQLAlchemy · REST API · JWT · HTML · CSS · Bootstrap · JavaScript

CareConnect is an educational healthcare management application that demonstrates how to build a Python backend, design a relational SQL database, expose REST APIs, authenticate users, enforce role-based access, and connect a browser-based frontend to an API.

It supports patient registration and login, doctor discovery, appointment booking and cancellation, doctor/admin appointment management, and access-controlled medical records.

**Important:** CareConnect is a learning and portfolio project, not a production Electronic Health Record (EHR), diagnostic system, or medical service. Use synthetic/demo data only. Do not enter real patient information. A real healthcare deployment requires professional security, privacy, legal, and regulatory review.

---

## Table of contents

1. [Project overview](#1-project-overview)
2. [Use cases](#2-use-cases)
3. [Features](#3-features)
4. [Technology stack](#4-technology-stack)
5. [Architecture and request flow](#5-architecture-and-request-flow)
6. [Project folder structure](#6-project-folder-structure)
7. [Prerequisites](#7-prerequisites)
8. [Ubuntu installation and setup](#8-ubuntu-installation-and-setup)
9. [Environment configuration](#9-environment-configuration)
10. [Database design](#10-database-design)
11. [Create doctor and admin accounts](#11-create-doctor-and-admin-accounts)
12. [Run the backend API](#12-run-the-backend-api)
13. [REST API reference](#13-rest-api-reference)
14. [Test with Swagger UI](#14-test-with-swagger-ui)
15. [Test with Postman](#15-test-with-postman)
16. [Run the Bootstrap frontend](#16-run-the-bootstrap-frontend)
17. [End-to-end workflow](#17-end-to-end-workflow)
18. [Verify MySQL data](#18-verify-mysql-data)
19. [Automated testing](#19-automated-testing)
20. [Git and GitHub](#20-git-and-github)
21. [Docker Compose](#21-docker-compose)
22. [Troubleshooting](#22-troubleshooting)
23. [Security and production considerations](#23-security-and-production-considerations)
24. [Future enhancements](#24-future-enhancements)
25. [Learning outcomes](#25-learning-outcomes)
26. [License](#26-license)

---

## 1. Project overview

CareConnect provides a simple digital workflow between patients, doctors, and administrators.

- **Patients** can create an account, log in, find doctors, book appointments, view their appointments, cancel eligible appointments, and view their own medical records.
- **Doctors** can log in, view appointments assigned to them, update appointment statuses, and create medical records for patients with an established appointment relationship.
- **Administrators** can perform privileged appointment and medical-record operations. In this starter implementation, admin accounts are created through a local command-line script rather than public registration.

### Main project objectives

- Build a REST API using Python and FastAPI.
- Connect the backend to MySQL using SQLAlchemy ORM.
- Model relational data using primary keys and foreign keys.
- Implement password hashing and JWT-based authentication.
- Implement role-based access control.
- Validate incoming data using Pydantic.
- Test endpoints using Swagger UI and Postman.
- Build a responsive frontend using HTML, CSS, Bootstrap, and JavaScript.
- Add automated tests and a Docker-based local deployment option.

---

## 2. Use cases

### Use case 1 — Patient registration

A new patient opens the CareConnect portal and submits their name, email, optional phone number, and password.

1. The frontend sends a `POST` request to `/api/v1/auth/register`.
2. FastAPI validates the submitted data.
3. The password is hashed; the original password is not stored.
4. The user is saved in the MySQL `users` table with the `patient` role.
5. The API returns the created patient profile.

### Use case 2 — Patient login

1. The patient submits their email and password.
2. The API verifies the password against the stored hash.
3. If the credentials are valid, the API returns a JWT access token.
4. The frontend sends the token in the `Authorization: Bearer <token>` header for protected requests.

### Use case 3 — Find a doctor

1. The patient requests `GET /api/v1/doctors`.
2. The API returns active doctor accounts.
3. An optional `search` query parameter filters by doctor name or specialization.
4. The patient selects a doctor for an appointment.

### Use case 4 — Book an appointment

1. The patient selects a doctor, date/time, and reason.
2. The frontend sends `POST /api/v1/appointments` with a valid patient token.
3. The API checks that the selected user is an active doctor.
4. The API rejects a past appointment time.
5. The API checks for an existing booked/confirmed appointment for that doctor at the exact same timestamp.
6. The appointment is saved with the initial `booked` status.

### Use case 5 — Doctor manages appointments

1. A doctor logs in using their staff account.
2. The doctor requests `GET /api/v1/appointments`.
3. The API returns appointments assigned to that doctor.
4. The doctor can update an appointment status using `PATCH /api/v1/appointments/{appointment_id}`.

Supported statuses are `booked`, `confirmed`, `completed`, and `cancelled`.

### Use case 6 — Doctor creates a medical record

1. The doctor selects a patient with whom they have an appointment relationship.
2. The doctor submits a diagnosis field and optional prescription/clinical notes.
3. The API checks the doctor's access to the patient.
4. The record is saved in `medical_records`.

Use fictional clinical text only. The application does not validate diagnoses or provide medical advice.

### Use case 7 — Patient views their records

A logged-in patient requests `GET /api/v1/medical-records/me`. The API uses the authenticated user's ID and returns only that patient's records.

---

## 3. Features

| Feature | Description |
|---|---|
| Patient registration | Create patient accounts through the API or frontend |
| Login | Verify credentials and issue JWT access tokens |
| Password hashing | Store password hashes rather than plaintext passwords |
| Role-based access | Separate patient, doctor, and admin permissions |
| Doctor directory | List active doctors and search by name/specialization |
| Appointment booking | Book appointments with future date/time |
| Appointment conflict check | Reject an existing booked/confirmed appointment at the same doctor and timestamp |
| Appointment management | List and update permitted appointment statuses |
| Medical records | Doctors/admins can create records subject to authorization checks |
| Patient record access | Patients can view their own records |
| API documentation | Interactive Swagger UI and ReDoc |
| Browser frontend | Bootstrap-based patient registration, login, and dashboard |
| Automated tests | pytest tests using an isolated SQLite database |
| Container setup | Dockerfile and Docker Compose configuration |

---

## 4. Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming language | Python 3.12+ recommended | Backend development |
| API framework | FastAPI | REST API endpoints |
| Database | MySQL 8 | Persistent relational data |
| ORM | SQLAlchemy 2.x | Database models and queries |
| Database driver | PyMySQL | Python-to-MySQL connection |
| Validation | Pydantic | Request/response validation |
| Authentication | JWT (`python-jose`) | Token-based authentication |
| Password hashing | Passlib + bcrypt | Password hash verification |
| Frontend | HTML5, CSS3, JavaScript | Browser interface |
| UI framework | Bootstrap 5 | Responsive layout and components |
| API testing | Swagger UI, Postman | Manual API testing |
| Automated testing | pytest, FastAPI TestClient | Backend tests |
| Deployment | Docker, Docker Compose | Local/staging container deployment |
| Version control | Git and GitHub | Source code management |

---

## 5. Architecture and request flow

```text
                    Patient / Doctor / Admin
                              |
                              v
                   HTML + CSS + Bootstrap
                         JavaScript
                              |
                       HTTP / JSON
                       Bearer JWT
                              |
                              v
                       FastAPI Router
                              |
                  Authentication / RBAC
                              |
                     Pydantic Schemas
                              |
                       SQLAlchemy ORM
                              |
                              v
                         MySQL 8
             +----------------+----------------+
             |                |                |
           users         appointments    medical_records
```

### Request lifecycle

1. A client sends an HTTP request to a FastAPI endpoint.
2. FastAPI validates the request body and parameters with Pydantic.
3. Protected routes validate the JWT and load the active user.
4. Role and ownership rules are checked.
5. SQLAlchemy executes the required database operation.
6. MySQL stores or returns the data.
7. FastAPI serializes the response and returns JSON.

---

## 6. Project folder structure

```text
healthcare_api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── init_db.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   └── routes.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── appointment.py
│   │   └── medical_record.py
│   │
│   └── schemas/
│       ├── __init__.py
│       ├── user.py
│       ├── appointment.py
│       └── medical_record.py
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── postman/
│   ├── CareConnect.postman_collection.json
│   └── CareConnect_Full_Test_Flow.postman_collection.json
│
├── scripts/
│   ├── __init__.py
│   └── create_staff.py
│
├── sql/
│   ├── schema.sql
│   └── verify.sql
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_api.py
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── README_PHASE2.md
```

### Important files

- `app/main.py` — creates the FastAPI application and registers routes.
- `app/api/routes.py` — contains authentication, doctor, appointment, and medical-record endpoints.
- `app/api/deps.py` — contains current-user and role authorization dependencies.
- `app/core/config.py` — loads environment settings.
- `app/core/database.py` — configures SQLAlchemy and database sessions.
- `app/core/security.py` — password hashing and JWT helpers.
- `app/models/` — SQLAlchemy database models.
- `app/schemas/` — Pydantic request and response schemas.
- `app/init_db.py` — creates database tables from SQLAlchemy metadata.
- `scripts/create_staff.py` — creates doctor/admin accounts from the command line.
- `frontend/` — browser-based patient portal.
- `tests/` — automated API tests.

---

## 7. Prerequisites

Recommended development environment:

- Ubuntu 22.04 or later.
- Python 3.12 or later; use a Python version supported by all installed dependencies.
- MySQL Server 8.
- Git.
- VS Code or another Python editor.
- Postman (optional, Swagger UI is also available).
- Internet access to install Python packages and load the Bootstrap CDN.

Check your installed versions:

```bash
python3 --version
mysql --version
git --version
```

---

## 8. Ubuntu installation and setup

### Step 1 — Update Ubuntu

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 2 — Install Python, MySQL, and Git

```bash
sudo apt install -y \
  python3 \
  python3-venv \
  python3-pip \
  mysql-server \
  git
```

Start MySQL:

```bash
sudo systemctl enable --now mysql
sudo systemctl status mysql
```

### Step 3 — Open the project folder

If you extracted the project into Downloads:

```bash
cd ~/Downloads/careconnect_complete_portfolio/healthcare_api
```

Use the actual extracted directory name if it differs.

### Step 4 — Create a virtual environment

The commands below use a virtual environment named `venv`:

```bash
python3 -m venv venv
source venv/bin/activate
```

Your terminal should show `(venv)`.

If you already created a virtual environment named `.venv`, activate that one instead:

```bash
source .venv/bin/activate
```

Do not create or activate multiple environments unnecessarily.

### Step 5 — Upgrade pip and install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Check SQLAlchemy:

```bash
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

The requirements file specifies SQLAlchemy `>=2.0.41,<2.1` to avoid the Python 3.14 annotation compatibility issue encountered with the earlier 2.0.40 version.

### Step 6 — Create the MySQL database

Open the MySQL shell:

```bash
sudo mysql
```

Run:

```sql
CREATE DATABASE careconnect
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'care_user'@'localhost'
IDENTIFIED BY 'CHANGE_THIS_STRONG_PASSWORD';

GRANT ALL PRIVILEGES ON careconnect.*
TO 'care_user'@'localhost';

FLUSH PRIVILEGES;
EXIT;
```

Replace the example password with a strong unique password.

### Step 7 — Test MySQL login

```bash
mysql -u care_user -p
```

Enter the password you configured.

Then:

```sql
SHOW DATABASES;
EXIT;
```

### Step 8 — Configure the environment file

Create `.env` from the example:

```bash
cp .env.example .env
```

Generate a secure random key:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(48))'
```

Open the environment file:

```bash
nano .env
```

Configure it:

```env
APP_NAME=CareConnect Healthcare API

DATABASE_URL=mysql+pymysql://care_user:CHANGE_THIS_STRONG_PASSWORD@127.0.0.1:3306/careconnect

SECRET_KEY=PASTE_YOUR_GENERATED_SECRET_HERE

ACCESS_TOKEN_EXPIRE_MINUTES=60

ALGORITHM=HS256

CORS_ORIGINS=["http://127.0.0.1:5500","http://localhost:5500"]
```

Save with `Ctrl+O`, Enter, then `Ctrl+X`.

If the MySQL password contains URL-reserved characters, URL-encode the password in `DATABASE_URL`.

### Step 9 — Initialize the database tables

From the project root, with the virtual environment active:

```bash
python -m app.init_db
```

Expected output:

```text
CareConnect database tables are ready.
```

The command creates missing tables using SQLAlchemy metadata. It does not automatically migrate existing table structures. Use Alembic for future schema changes.

---

## 9. Environment configuration

The `.env` file contains local configuration.

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application title |
| `DATABASE_URL` | MySQL connection string |
| `SECRET_KEY` | JWT signing secret |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry in minutes |
| `ALGORITHM` | JWT signing algorithm |
| `CORS_ORIGINS` | Allowed browser frontend origins |

**Never commit `.env` to GitHub.** Keep `.env.example` populated with placeholders only.

---

## 10. Database design

CareConnect uses three main relational tables.

### 10.1 `users`

| Column | Type / purpose |
|---|---|
| `id` | Primary key |
| `full_name` | User's display name |
| `email` | Unique email address |
| `phone` | Optional phone number |
| `password_hash` | Hashed password |
| `role` | `patient`, `doctor`, or `admin` |
| `specialization` | Optional doctor specialization |
| `is_active` | Account active flag |
| `created_at` | Creation timestamp |

### 10.2 `appointments`

| Column | Type / purpose |
|---|---|
| `id` | Primary key |
| `patient_id` | Foreign key to `users.id` |
| `doctor_id` | Foreign key to `users.id` |
| `scheduled_at` | Appointment date and time |
| `reason` | Reason for visit |
| `status` | Appointment status |
| `notes` | Optional notes |
| `created_at` | Creation timestamp |

### 10.3 `medical_records`

| Column | Type / purpose |
|---|---|
| `id` | Primary key |
| `patient_id` | Foreign key to `users.id` |
| `doctor_id` | Foreign key to `users.id` |
| `appointment_id` | Optional foreign key to `appointments.id` |
| `diagnosis` | Demo diagnosis text |
| `prescription` | Optional prescription text |
| `clinical_notes` | Optional clinical notes |
| `created_at` | Creation timestamp |

### Relationships

```text
users
  |
  |----< appointments.patient_id
  |
  |----< appointments.doctor_id
  |
  |----< medical_records.patient_id
  |
  |----< medical_records.doctor_id

appointments
  |
  |----< medical_records.appointment_id (optional)
```

A user can be associated with many appointments as a patient and many appointments as a doctor. A patient can have multiple medical records. A record can optionally reference an appointment.

The `foreign_keys` relationship configuration in the ORM is important because both `patient_id` and `doctor_id` reference the `users` table.

### SQL schema file

The reference DDL is available at:

```text
sql/schema.sql
```

The application currently creates tables through SQLAlchemy in `app/init_db.py`.

---

## 11. Create doctor and admin accounts

Public registration creates **patient accounts only**. This prevents a public user from registering themselves as a doctor or administrator.

Use the staff creation utility from the project root.

### Create a doctor

```bash
python -m scripts.create_staff \
  --role doctor \
  --name "Dr Demo" \
  --email doctor@example.com \
  --specialization "General Medicine"
```

Enter a password when prompted. Use a password with at least eight characters.

### Create an administrator

```bash
python -m scripts.create_staff \
  --role admin \
  --name "Care Admin" \
  --email admin@example.com
```

### Verify staff accounts

```sql
USE careconnect;

SELECT id, full_name, email, role, specialization
FROM users;
```

Record the doctor's numeric `id`. You will need it when testing appointment booking.

---

## 12. Run the backend API

From the project root:

```bash
source venv/bin/activate
```

If your environment is named `.venv`, activate `.venv` instead.

Start the API:

```bash
python -m uvicorn app.main:app --reload
```

The development server runs at:

```text
http://127.0.0.1:8000
```

Useful URLs:

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000/` | API root |
| `http://127.0.0.1:8000/health` | Health check |
| `http://127.0.0.1:8000/docs` | Swagger UI |
| `http://127.0.0.1:8000/redoc` | ReDoc |

Stop the server with `Ctrl+C`.

---

## 13. REST API reference

Base URL:

```text
http://127.0.0.1:8000/api/v1
```

### Authentication

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Register a patient |
| POST | `/auth/login` | Public | Authenticate and receive JWT |

### Users and doctors

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/users/me` | Authenticated | Get current user profile |
| GET | `/doctors` | Public | List active doctors |
| GET | `/doctors?search=general` | Public | Search doctor name/specialization |

### Appointments

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/appointments` | Patient | Book appointment |
| GET | `/appointments` | Authenticated | List appointments visible to current role |
| PATCH | `/appointments/{appointment_id}` | Owner / doctor / admin, subject to rules | Update appointment status |

### Medical records

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/medical-records` | Doctor / admin | Create a medical record |
| GET | `/medical-records/me` | Patient | List the patient's own records |
| GET | `/patients/{patient_id}/medical-records` | Doctor / admin, subject to rules | List permitted patient records |

### Example: Register a patient

`POST /api/v1/auth/register`

```json
{
  "full_name": "Aarav Sharma",
  "email": "aarav@example.com",
  "phone": "9876543210",
  "password": "StrongPass123"
}
```

### Example: Login

`POST /api/v1/auth/login`

This endpoint expects form data, not JSON:

```text
username=aarav@example.com
password=StrongPass123
```

The response contains:

```json
{
  "access_token": "YOUR_JWT_ACCESS_TOKEN",
  "token_type": "bearer"
}
```

### Example: Book an appointment

`POST /api/v1/appointments`

Add a Bearer token for the patient.

```json
{
  "doctor_id": 2,
  "scheduled_at": "2027-01-20T10:30:00",
  "reason": "General consultation"
}
```

Use a future date/time and a doctor ID that exists in your database. The example date is illustrative; choose a future date when testing.

### Example: Confirm an appointment

`PATCH /api/v1/appointments/1`

Use the doctor's token:

```json
{
  "status": "confirmed",
  "notes": "Appointment confirmed"
}
```

### Example: Create a medical record

`POST /api/v1/medical-records`

Use a doctor or admin token. For a doctor, the patient must have an appointment relationship with that doctor.

```json
{
  "patient_id": 1,
  "appointment_id": 1,
  "diagnosis": "Synthetic demo entry",
  "prescription": "Demo text only",
  "clinical_notes": "Fictional test data"
}
```

### Common HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Request succeeded |
| 201 | Resource created |
| 400 | Business rule validation failed |
| 401 | Missing, invalid, or expired token |
| 403 | Authenticated user is not permitted |
| 404 | Resource not found |
| 409 | Duplicate email or appointment conflict |
| 422 | Request validation error |

---

## 14. Test with Swagger UI

Start the API:

```bash
python -m uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Recommended manual test sequence:

1. Register a patient with `POST /api/v1/auth/register`.
2. Log in with `POST /api/v1/auth/login`.
3. Copy the returned `access_token`.
4. Authorize protected requests using the Bearer token.
5. Call `GET /api/v1/users/me`.
6. Call `GET /api/v1/doctors`.
7. Create a doctor account using the staff CLI if none exists.
8. Book an appointment using `POST /api/v1/appointments`.
9. Log in as the doctor and list appointments.
10. Confirm the appointment using `PATCH /api/v1/appointments/{id}`.
11. Create a synthetic medical record using the doctor's token.
12. Log in as the patient and call `GET /api/v1/medical-records/me`.

Use different tokens for patient, doctor, and admin testing.

---

## 15. Test with Postman

Import:

```text
postman/CareConnect_Full_Test_Flow.postman_collection.json
```

Set the collection variable:

```text
base_url = http://127.0.0.1:8000/api/v1
```

The collection includes representative requests for:

- Patient registration.
- Patient login.
- Current user profile.
- Doctor listing.
- Appointment booking.
- Appointment listing.
- Patient medical records.

### Login configuration

For the login request:

1. Select `POST`.
2. Set the URL to `{{base_url}}/auth/login`.
3. Select Body.
4. Select `x-www-form-urlencoded`.
5. Add `username` with the registered email.
6. Add `password` with the account password.
7. Send the request.

Use the returned `access_token` as a Bearer token for protected endpoints.

The complete live endpoint schema is also available in Swagger UI.

---

## 16. Run the Bootstrap frontend

The frontend is a separate static web application. It communicates with the FastAPI backend through HTTP requests.

### Frontend files

```text
frontend/
├── index.html
├── styles.css
└── app.js
```

### Step 1 — Start the backend

In Terminal 1, from the project root:

```bash
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

### Step 2 — Start the frontend server

Open Terminal 2:

```bash
cd ~/Downloads/careconnect_complete_portfolio/healthcare_api/frontend
python3 -m http.server 5500
```

### Step 3 — Open the frontend

Visit:

```text
http://127.0.0.1:5500
```

### Frontend functionality

- Patient registration.
- Patient login.
- Patient dashboard.
- Doctor listing.
- Appointment booking.
- Appointment cancellation.
- Medical record viewing.
- Logout.

### CORS configuration

The backend must allow the frontend origin.

In `.env`:

```env
CORS_ORIGINS=["http://127.0.0.1:5500","http://localhost:5500"]
```

Restart FastAPI after modifying `.env`.

The demo stores the JWT in browser `localStorage`. This is a simple learning implementation, not a complete production authentication strategy. A production application should use a reviewed token-storage, session, CSRF, and XSS protection design.

---

## 17. End-to-end workflow

Use the following sequence to verify the main application flow:

```text
Patient Registration
        |
        v
Patient Login
        |
        v
Receive JWT Token
        |
        v
View Doctor Directory
        |
        v
Select Doctor
        |
        v
Book Appointment
        |
        v
Doctor Login
        |
        v
Doctor Views Appointment
        |
        v
Doctor Confirms Appointment
        |
        v
Doctor Creates Medical Record
        |
        v
Patient Logs In
        |
        v
Patient Views Own Medical Record
```

This workflow demonstrates API integration, database persistence, authentication, authorization, and frontend/backend communication.

---

## 18. Verify MySQL data

Open the MySQL shell:

```bash
sudo mysql
```

Select the database:

```sql
USE careconnect;
```

Show the tables:

```sql
SHOW TABLES;
```

Inspect users:

```sql
SELECT id, full_name, email, role, specialization, is_active
FROM users;
```

Inspect appointments:

```sql
SELECT *
FROM appointments
ORDER BY scheduled_at DESC;
```

Inspect medical records:

```sql
SELECT *
FROM medical_records
ORDER BY created_at DESC;
```

### Join appointments with patient and doctor

```sql
SELECT
    a.id AS appointment_id,
    p.full_name AS patient_name,
    d.full_name AS doctor_name,
    a.scheduled_at,
    a.reason,
    a.status
FROM appointments AS a
INNER JOIN users AS p
    ON a.patient_id = p.id
INNER JOIN users AS d
    ON a.doctor_id = d.id
ORDER BY a.scheduled_at;
```

### Count appointments by status

```sql
SELECT
    status,
    COUNT(*) AS total_appointments
FROM appointments
GROUP BY status;
```

### Run the verification SQL file

From the project root:

```bash
mysql -u care_user -p careconnect < sql/verify.sql
```

The SQL verification file includes table inspection, data queries, appointment counts, and a patient/doctor join.

---

## 19. Automated testing

The project includes pytest tests.

Tests use a separate in-memory SQLite database through FastAPI dependency overrides. They do not use or delete your MySQL application data.

Install test dependencies if needed:

```bash
python -m pip install pytest httpx
```

Run all tests from the project root:

```bash
pytest -v
```

Run a particular test file:

```bash
pytest -v tests/test_api.py
```

The included tests cover:

- Root and health endpoints.
- Patient registration.
- Duplicate email rejection.
- Successful login and profile retrieval.
- Invalid login.
- Authentication requirement.
- Patient restriction on medical-record creation.

A passing test suite is useful evidence, but it does not replace security testing, integration testing against MySQL, or real deployment checks.

---

## 20. Git and GitHub

### Step 1 — Create a GitHub repository

Create an empty repository, for example:

```text
careconnect-healthcare-api
```

### Step 2 — Initialize Git

From the project root:

```bash
git init
```

### Step 3 — Review ignored files

Check `.gitignore` and ensure `.env`, virtual environments, Python caches, and generated secrets are excluded.

```bash
git status
```

### Step 4 — Stage files

```bash
git add .
```

Review what will be committed:

```bash
git status
git diff --cached
```

### Step 5 — Commit

```bash
git commit -m "Build CareConnect healthcare management API"
```

### Step 6 — Push to GitHub

```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/careconnect-healthcare-api.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

If a remote already exists, inspect it:

```bash
git remote -v
```

Do not add a duplicate remote.

### Suggested GitHub repository description

```text
CareConnect is a healthcare appointment and medical-record management
REST API built with Python, FastAPI, MySQL, SQLAlchemy, JWT authentication,
and a responsive Bootstrap frontend.
```

Never commit `.env`, passwords, tokens, database backups, or patient information.

---

## 21. Docker Compose

The repository includes a Dockerfile and Docker Compose configuration for local/staging use.

### Prerequisites

Install Docker Engine and the Docker Compose plugin using the official Docker instructions for your Ubuntu release.

Check:

```bash
docker --version
docker compose version
```

### Step 1 — Create a root `.env`

From the project root:

```bash
nano .env
```

Example values:

```env
MYSQL_PASSWORD=replace_with_a_long_random_password
MYSQL_ROOT_PASSWORD=replace_with_another_long_random_password
SECRET_KEY=replace_with_a_long_random_secret
```

Use unique strong values. Do not commit this file.

### Step 2 — Build and start containers

```bash
docker compose up --build -d
```

### Step 3 — Check services

```bash
docker compose ps
```

View API logs:

```bash
docker compose logs -f api
```

### Step 4 — Open API documentation

```text
http://127.0.0.1:8000/docs
```

### Step 5 — Stop containers

```bash
docker compose down
```

The named MySQL volume is retained when using `docker compose down`.

**Destructive operation:** This command deletes the Compose volumes, including the database data:

```bash
docker compose down -v
```

Do not run it unless you intentionally want to remove the stored database volume.

The included Docker setup is for local/staging demonstration. Review secrets, persistent storage, migrations, networking, health checks, and operational settings before using it publicly.

---

## 22. Troubleshooting

### Problem 1 — `ModuleNotFoundError`

Example:

```text
ModuleNotFoundError: No module named 'pymysql'
```

Solution:

```bash
source venv/bin/activate
python -m pip install -r requirements.txt
```

Use the name of your actual virtual environment.

### Problem 2 — SQLAlchemy Python 3.14 annotation error

Example:

```text
TypeError: descriptor '__getitem__' requires a 'typing.Union' object
```

Use the updated SQLAlchemy requirement:

```bash
python -m pip install --upgrade "SQLAlchemy>=2.0.41,<2.1"
```

Verify:

```bash
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

### Problem 3 — MySQL connection refused

Check the service:

```bash
sudo systemctl status mysql
```

Start it if necessary:

```bash
sudo systemctl start mysql
```

Check the `.env` connection URL and database credentials.

### Problem 4 — `Access denied for user`

Check the MySQL user, password, host, and grants.

```bash
sudo mysql
```

```sql
SHOW GRANTS FOR 'care_user'@'localhost';
```

### Problem 5 — `AmbiguousForeignKeysError`

When two foreign keys connect the same pair of tables, specify the correct `foreign_keys` argument on each SQLAlchemy relationship.

For example, `User.medical_records` must identify `MedicalRecord.patient_id`, because both `patient_id` and `doctor_id` refer to `users.id`.

### Problem 6 — Doctor already exists

The staff creation utility prevents duplicate email addresses.

Inspect existing accounts:

```sql
SELECT id, email, role FROM users;
```

Use another email or use the existing doctor account.

### Problem 7 — Frontend CORS error

Check that the frontend origin is included in `CORS_ORIGINS` in `.env`.

Restart the backend after updating the setting.

### Problem 8 — `401 Unauthorized`

- Confirm that you logged in successfully.
- Copy the complete access token.
- Use `Authorization: Bearer YOUR_TOKEN`.
- Check whether the token has expired.
- Verify that you are using the correct user account.

### Problem 9 — `403 Forbidden`

The user is authenticated but does not have permission for the operation.

For example, patients cannot create medical records. Use the appropriate doctor/admin account for staff-only operations.

### Problem 10 — Appointment booking fails

Check that:

- The doctor ID exists.
- The doctor account is active.
- The scheduled date/time is in the future.
- The doctor does not already have a booked/confirmed appointment at that exact timestamp.
- The request uses a patient access token.

---

## 23. Security and production considerations

CareConnect is an educational portfolio application. The current implementation is not suitable for real patient data or public healthcare operations without significant additional work.

Before any real deployment, address at least the following:

1. **HTTPS:** Serve the application through HTTPS.
2. **Secrets:** Store database passwords and JWT signing keys in a proper secrets manager.
3. **Database security:** Keep MySQL on a private network; do not expose port 3306 publicly.
4. **Authorization:** Review every patient, doctor, and admin data-access path.
5. **Audit logging:** Record access to and modification of sensitive records.
6. **Encryption:** Define encryption at rest, in transit, backup encryption, and key management.
7. **Consent and privacy:** Implement consent, retention, deletion, and access-revocation workflows.
8. **Authentication:** Add email verification, password reset, rate limiting, account lockout, and session/token revocation.
9. **Migrations:** Use Alembic for version-controlled database migrations.
10. **Backups:** Implement encrypted backups and recovery testing.
11. **Monitoring:** Add structured logs, error monitoring, and service health monitoring.
12. **Concurrency:** Use proper database transactions and appointment-slot constraints to prevent simultaneous booking races.
13. **Frontend security:** Review token storage, XSS, CSRF, content security policy, and dependency security.
14. **Compliance:** Obtain legal and security review for applicable privacy and healthcare requirements, including India's Digital Personal Data Protection framework where applicable.

Do not use the sample clinical fields as a substitute for a validated clinical record system. Do not use this project to diagnose or treat patients.

---

## 24. Future enhancements

Possible next versions:

### Version 2
- Doctor availability and appointment slot management.
- Appointment rescheduling.
- Patient profile editing.
- Pagination and advanced filtering.
- Alembic migrations.
- More integration tests against MySQL.

### Version 3
- Email notifications for appointment confirmation.
- SMS reminders through a notification provider.
- Consultation fee and payment gateway integration.
- Private report upload with controlled access.
- Doctor schedule management.

### Version 4
- Admin analytics dashboard.
- Appointment and revenue reports.
- Audit log viewer.
- Monitoring and deployment automation.
- CI/CD pipeline using GitHub Actions.

---

## 25. Learning outcomes

By completing CareConnect, you can demonstrate practical experience with:

- Python programming and modular project organization.
- FastAPI route and dependency development.
- REST API methods and HTTP status codes.
- SQL database creation and relational design.
- SQLAlchemy ORM models and relationships.
- Primary keys, foreign keys, joins, and aggregate queries.
- Password hashing and JWT authentication.
- Role-based access control.
- Pydantic validation.
- Browser-to-API integration using JavaScript `fetch`.
- Responsive UI development with Bootstrap.
- Swagger and Postman API testing.
- pytest automated testing.
- Git and GitHub workflow.
- Docker and Docker Compose fundamentals.

### Suggested resume description

**CareConnect — Healthcare Appointment & Records Management System**

Developed an educational healthcare management application using Python, FastAPI, MySQL, SQLAlchemy, and Bootstrap. Implemented JWT-based authentication, role-based authorization, patient registration, doctor discovery, appointment booking and status management, and access-controlled medical records. Designed relational database models, documented REST endpoints with Swagger, tested APIs using Postman, and added automated tests using pytest.

---

## 26. License

This project is intended for learning, demonstration, and portfolio development. Add an explicit open-source license file (for example, MIT) if you intend to distribute the repository under that license.

---

**CareConnect — Learn Python, SQL, REST APIs, authentication, and full-stack integration through one practical project.**
