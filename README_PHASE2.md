# CareConnect Phase 2 — API testing, MySQL, frontend, tests and deployment

Use synthetic patient data only. This is a portfolio project, not a production EHR.

## 1. Update dependencies and initialize MySQL

```bash
cd healthcare_api
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
sudo systemctl status mysql
python -m app.init_db
```

The database tables are created explicitly by `app.init_db`; importing the API no longer attempts to connect to MySQL.

## 2. Verify MySQL data

```bash
sudo mysql
```

```sql
USE careconnect;
SHOW TABLES;
SELECT id, full_name, email, role FROM users;
SELECT * FROM appointments;
SELECT * FROM medical_records;
```

Or run:

```bash
mysql -u care_user -p careconnect < sql/verify.sql
```

Create a demo doctor/admin using a password prompt:

```bash
python -m scripts.create_staff --role doctor --name "Dr Demo" --email doctor@example.com --specialization "General Medicine"
python -m scripts.create_staff --role admin --name "Care Admin" --email admin@example.com
```

## 3. Swagger API testing

Start API:

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. Test:
1. Register patient (`POST /api/v1/auth/register`).
2. Login (`POST /api/v1/auth/login`) using form fields `username` (email) and `password`.
3. Copy `access_token`, authorize protected requests with Bearer token.
4. Get profile (`GET /api/v1/users/me`).
5. List doctors (`GET /api/v1/doctors`).
6. Book a future appointment (`POST /api/v1/appointments`).
7. Login as doctor and list appointments; confirm with `PATCH /api/v1/appointments/{id}`.
8. Doctor creates synthetic medical record (`POST /api/v1/medical-records`).
9. Patient views own records (`GET /api/v1/medical-records/me`).

## 4. Postman testing

Import `postman/CareConnect.postman_collection.json`. Set `base_url` to `http://127.0.0.1:8000/api/v1`. Login uses `x-www-form-urlencoded`, not JSON. Copy token into Bearer Token authorization for protected requests. Swagger provides the complete current endpoint schema.

## 5. Run Bootstrap frontend

Keep API running. In a second terminal:

```bash
cd healthcare_api/frontend
python3 -m http.server 5500
```

Open `http://127.0.0.1:5500`. The frontend supports patient registration/login, doctor listing, booking/cancellation, and patient record viewing.

If CORS blocks requests, set exact origins in `.env`:

```env
CORS_ORIGINS=["http://127.0.0.1:5500","http://localhost:5500"]
```

Restart FastAPI after changing `.env`. The demo stores JWT in browser localStorage; do not treat that as a production security design.

## 6. Automated tests

Tests use in-memory SQLite, isolated from your MySQL database:

```bash
pytest -v
```

They cover health, patient registration, duplicate email, login, invalid login, authentication and role restrictions.

## 7. GitHub

```bash
git init
git add .
git status
git diff --cached
git commit -m "Build CareConnect healthcare API and Bootstrap frontend"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/careconnect-healthcare-api.git
git push -u origin main
```

Never commit `.env`, secrets, tokens, database dumps or real patient data.

## 8. Docker Compose

Create root `.env` with strong unique values:

```env
MYSQL_PASSWORD=use_a_long_random_password
MYSQL_ROOT_PASSWORD=use_another_long_random_password
SECRET_KEY=use_a_long_random_secret
```

Run:

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f api
```

Open `http://127.0.0.1:8000/docs`. Stop with `docker compose down`. `docker compose down -v` also deletes the database volume and its data.

## 9. Production checklist

Before public deployment: use HTTPS/reverse proxy, private managed MySQL, secret manager, strict CORS, migrations (Alembic), backups, monitoring, audit logging, rate limits, reviewed authentication and authorization, encryption, consent/retention workflows and applicable legal/privacy review. Disable reload/debug. Do not process real patient records with this demo.
