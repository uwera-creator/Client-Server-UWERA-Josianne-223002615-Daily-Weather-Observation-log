# Project 105 — Daily Weather Observation Log

**Author:** UWERA Josiane · Student ID 223002615

**Start here.** This is the implementation of topic 105 from your spreadsheet: **Django server + Next.js client + Supabase database and authentication integration**. A local demo works without Supabase credentials so you can demonstrate the main features immediately.

## What is included

- Source for Django REST API and Next.js frontend.
- Database migrations, 3 fictional stations and 10 sample observations.
- Temperature line chart, monthly rainfall average, list/create/detail pages.
- Server-side rejection of 90°C, negative rain and duplicate station/hour.
- Supabase email/password login and verified observer-role access.
- Sorting, pagination, 22 Django tests and 3 curl checks.
- Project report, API guide, demo script, requirement checklist and verified screenshots.

**Important:** local demo is not a substitute for real Supabase login/database if your instructor requires those. You must provide your own Supabase credentials; no passwords or deployed website are included. The app logs user-entered readings, not external weather forecasts.

## Fast local start

Requirements: **Python 3.10 or newer**, **Node.js 22 LTS or newer**, npm, internet for installing dependencies. These commands are for your own computer after extracting the ZIP. Open a terminal in the extracted `daily-weather` folder.

### Terminal 1 — Django

```bash
cd backend
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.\.venv\Scripts\Activate.ps1` (or use `.\.venv\Scripts\python.exe` instead of `python` below).
- macOS/Linux: `source .venv/bin/activate`

Then:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`:

- Windows PowerShell: `Copy-Item .env.example .env`
- macOS/Linux: `cp .env.example .env`

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

Leave this terminal running. Local demo uses SQLite and an observer identity, only with DEBUG enabled.

### Terminal 2 — Next.js

From the extracted project root:

```bash
cd frontend
npm ci
```

Copy `.env.local.example` to `.env.local`:

- Windows PowerShell: `Copy-Item .env.local.example .env.local`
- macOS/Linux: `cp .env.local.example .env.local`

```bash
npm run dev
```

Open **http://localhost:3000** in your browser. You should see the overview, sample station data and a temperature chart. If the login page is opened in demo mode, click **Open demo workspace**.

### Quick demonstration

1. Pick a station and inspect its chart.
2. Open **Record reading**. Enter 24.5°C, 2 mm, and a fresh station/hour. Save; expected 201.
3. Submit **90°C**; expected 400 with a visible temperature error.
4. Submit twice in the same station/hour; expected 400 duplicate-hour error.
5. Show the observation list's sort selector, details and monthly rainfall panel.

See `docs/DEMO_AND_SUBMISSION.md` for the checkpoint explanation and evidence worksheets.

## Connect the real Supabase project

1. Create a Supabase project. Wait until its database is ready.
2. Open **Connect**, choose a **session pooler** connection (port 5432), and copy its PostgreSQL URI. URL-encode reserved characters in your database password.
3. Edit `backend/.env`:

```dotenv
DEBUG=true
WEATHER_DEMO_MODE=false
SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_ANON_KEY=YOUR_PUBLIC_ANON_OR_PUBLISHABLE_KEY
DATABASE_URL=postgresql://postgres.YOUR_PROJECT:ENCODED_PASSWORD@YOUR_SESSION_POOLER:5432/postgres?sslmode=require
```

Keep your own Django secret and allowed hosts from the example. Use the actual URI provided by Supabase, not the placeholder above. This URL is a private backend secret. Do not place it in frontend settings.

4. Stop Django. In the backend environment run `python manage.py migrate` and `python manage.py seed_demo`. These now create and seed the Supabase PostgreSQL tables instead of SQLite.
5. In Supabase **SQL Editor**, run `supabase/01_hardening_and_aggregate.sql`. It enables RLS, revokes direct client access, creates a normalizing trigger and the SQL aggregate view. The backend's privileged server-side database user is intentionally the only data access path.
6. In **Authentication > Users**, create an email/password user; mark/confirm its email as appropriate for your project's settings. Replace the sample email in `supabase/02_assign_observer_role.sql` with your user's email and run it to assign the observer role.
7. Edit `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api
NEXT_PUBLIC_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=YOUR_PUBLIC_ANON_OR_PUBLISHABLE_KEY
```

8. Restart Django and Next.js. Open `/login` and sign in with your new account. The frontend attaches the access token; Django checks it and requires `app_metadata.role=observer`.
9. Submit a reading and show the saved row in Supabase's table editor. For the aggregate exercise, run `SELECT * FROM public.monthly_rainfall ORDER BY month;`.

Do not expose a service-role key, database password or backend secret. Do not authorize using user_metadata. If role is changed, sign out/in. No sign-up UI is needed for the specified login-only assignment; accounts are provisioned by the administrator.

## Three curl commands (required stretch goal)

These commands work in local demo. They use station ID 1 and a fresh hour; change the date/hour if you rerun them. For real mode add `-H "Authorization: Bearer YOUR_ACCESS_TOKEN"` to each command. On Windows PowerShell use `curl.exe` and suitable PowerShell JSON quoting, or run the included Bash script in Git Bash/WSL.

**1 — Success (201):**

```bash
curl -i -X POST http://127.0.0.1:8000/api/observations/ -H 'Content-Type: application/json' -d '{"station_id":1,"temp_c":24.5,"rain_mm":2,"observed_at":"2026-12-16T09:10:00Z"}'
```

**2 — Invalid temperature (400):**

```bash
curl -i -X POST http://127.0.0.1:8000/api/observations/ -H 'Content-Type: application/json' -d '{"station_id":1,"temp_c":90,"rain_mm":2,"observed_at":"2026-12-16T10:10:00Z"}'
```

**3 — Duplicate station/hour after command 1 (400):**

```bash
curl -i -X POST http://127.0.0.1:8000/api/observations/ -H 'Content-Type: application/json' -d '{"station_id":1,"temp_c":25,"rain_mm":1,"observed_at":"2026-12-16T09:59:00Z"}'
```

Or run `bash scripts/api_smoke.sh` from the root; optionally set BASE, TOKEN, STATION_ID and STAMP.

## Tests and production build

From backend, with its virtual environment activated:

```bash
python manage.py test weather --verbosity 2
```

From frontend:

```bash
npm run typecheck
npm run build
npm run start
```

See `docs/VERIFICATION.md` for actual local results. Supabase token responses are mocked in auth tests; no real Supabase project was available during generation.

## File guide

| Folder/file | Purpose |
|---|---|
| `backend/` | Django API, private configuration, migrations, tests, seed command |
| `frontend/` | Next.js routes, Supabase login, responsive UI, chart |
| `supabase/` | Hardening/aggregate SQL and observer assignment |
| `scripts/api_smoke.sh` | Three runnable curl checks |
| `docs/PROJECT_REPORT.md` | Report to personalize and submit |
| `docs/API.md` | API contract and status-code examples |
| `docs/DEMO_AND_SUBMISSION.md` | Demo, Network hunt, bug-bash worksheet |
| `docs/DEPLOYMENT.md` | Step-by-step Vercel + Render + Supabase deployment |
| `docs/DEPLOY_CHECKLIST.txt` | Printable go-live checklist |
| `render.yaml` | One-click Render blueprint for the Django API |
| `docs/VERIFICATION.md` | Build/test evidence and limitations |
| `docs/screenshots/` | Actual local demo screenshots |

## Troubleshooting

- **Cannot reach Django:** check terminal 1, use port 8000, and verify NEXT_PUBLIC_API_URL. Restart Next.js after environment edits.
- **CORS error:** backend CORS_ALLOWED_ORIGINS must exactly match the frontend origin, e.g. `http://localhost:3000` (not `http://127.0.0.1:3000` unless also listed).
- **401:** sign in again; check matching Supabase URLs/keys and WEATHER_DEMO_MODE=false in real mode.
- **403:** assign the observer role in app_metadata via the SQL file, then sign out/in.
- **503 auth service:** check backend's Supabase URL/key and connectivity.
- **Duplicate hour:** use a different station or a different UTC hour; changing only minutes will not work.
- **Database connection fails:** use Supabase's actual session-pooler URI, correct encoded password and `sslmode=require`.
- **No chart:** pick a station with readings or create a reading; the empty state is intentional.
- **Node version error:** install Node.js 22 LTS and reopen your terminal.
- **Port already used:** stop the other process or update both URLs/origins consistently.

## Deploy online (Vercel + Render)

Vercel hosts the **Next.js frontend**; it cannot run Django. Deploy the API to Render (included `render.yaml`) and the client to Vercel, with Supabase for database and login. Full steps, environment-variable tables and a verification checklist are in **`docs/DEPLOYMENT.md`**, with a printable summary in `docs/DEPLOY_CHECKLIST.txt`. No live deployment is included or claimed.

## Hosting notes (optional; no deployment is included)

Set `DEBUG=false`, `WEATHER_DEMO_MODE=false`, a random DJANGO_SECRET_KEY, real database/auth settings, ALLOWED_HOSTS and CORS_ALLOWED_ORIGINS for your HTTPS frontend. Run migrations and use a managed Django service with Gunicorn (e.g. `gunicorn config.wsgi:application --bind 127.0.0.1:8000`) behind an HTTPS reverse proxy. Build the Next.js client with its public environment variables pointing to the HTTPS API. Do not deploy the unauthenticated demo or SQLite database. Follow your hosting provider's managed ingress guidance. Restrict the private database credentials and manage backups.

Frontend: https://client-server-uwera-josianne-223002-psi.vercel.app/login
Repository: https://github.com/uwera-creator/...

The live Vercel frontend requires the Django API to be running.
The API is included in the ZIP and verified locally (22 tests passing,
screenshots in docs/screenshots). Cloud hosting of the Python API was
not completed before the deadline.

**Before submitting:** fill your report's identity fields, gather any required live Supabase evidence, and comply with your course's AI-assistance policy.

---

© 2026 **UWERA Josiane** (Student ID: 223002615). All rights reserved. See `COPYRIGHT.txt`.
