# Deployment guide — Vercel + Render + Supabase

**Read this first:** Vercel runs the Next.js frontend only. Vercel cannot host Django because it runs short-lived serverless functions, not a persistent Python process. The working topology is:

```text
Browser
  |  HTTPS
  v
Vercel (Next.js frontend)
  |  fetch JSON + Bearer token
  v
Render (Django + Gunicorn)
  |  private PostgreSQL connection
  v
Supabase (PostgreSQL + Auth)
```

These files are configuration guidance. They were **not executed against a live Render or Vercel account**, so treat the first deployment as a test. Allow about 40–60 minutes.

## 0. Before you deploy

- [ ] The project runs locally (README quick start).
- [ ] You have a GitHub account, a Vercel account and a Render account (free tiers are fine).
- [ ] You have a Supabase project with its **session pooler** connection URI.
- [ ] `backend/.env` and `frontend/.env.local` are **not** committed (`git status` must not list them).
- [ ] Your instructor permits public hosting; never publish real personal data.

## 1. Push to GitHub

```bash
cd daily-weather
git init
git add .
git commit -m "Project 105 Daily Weather"
git branch -M main
git remote add origin https://github.com/YOURNAME/daily-weather.git
git push -u origin main
```

Confirm on GitHub that `.env`, `.env.local`, `node_modules`, `.next` and `db.sqlite3` are absent.

## 2. Deploy Django to Render

1. Render Dashboard → **New +** → **Blueprint** (uses the included `render.yaml`) → connect the repo → Apply.
   If Blueprint import is unavailable, choose **New + → Web Service** and copy the settings from the table below.
2. Render prompts for the values marked `sync: false`. Enter them:

| Variable | Value | Notes |
|---|---|---|
| `ALLOWED_HOSTS` | `daily-weather-api.onrender.com` | Use the exact hostname Render assigned |
| `CORS_ALLOWED_ORIGINS` | `https://your-app.vercel.app` | Exact origin, `https://`, no trailing slash |
| `SUPABASE_URL` | `https://xxxx.supabase.co` | Public project URL |
| `SUPABASE_ANON_KEY` | your anon/publishable key | Public key, safe for the browser |
| `DATABASE_URL` | `postgresql://...:5432/postgres?sslmode=require` | Session pooler URI; URL-encode the password |

`DJANGO_SECRET_KEY` is generated automatically by the blueprint.

3. Manual Web Service settings, if you are not using the blueprint:

| Field | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt && python manage.py migrate --noinput` |
| Start Command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 60` |
| Health Check Path | `/api/health/` |
| Environment | Python 3, `PYTHON_VERSION=3.12.0` |

4. Wait for **Live**, then open `https://daily-weather-api.onrender.com/api/health/`.

Expected: `{"status": "ok", "mode": "supabase"}`. If it says `demo`, `WEATHER_DEMO_MODE` is still true—fix it before grading.

> The free plan sleeps after inactivity. The first request after a pause can take ~50 seconds; open the health URL once before your demo.

## 3. Prepare Supabase

1. SQL Editor → run `supabase/01_hardening_and_aggregate.sql`. This enables RLS, revokes direct client table access, adds the hour-normalizing trigger and the `monthly_rainfall` view.
2. Authentication → **Users** → create your observer account (email + password).
3. Edit `supabase/02_assign_observer_role.sql` with that email and run it. This sets `app_metadata.role = observer`.
4. Authentication → **URL Configuration**:
   - Site URL: `https://your-app.vercel.app`
   - Redirect URLs: add the same URL.
5. Confirm the tables exist: `stations` and `observations` (created by `migrate` during the Render build).

## 4. Deploy the frontend to Vercel

1. Vercel → **Add New → Project** → import the same GitHub repo.
2. **Root Directory** → `frontend` (Edit → select folder). Framework preset auto-detects Next.js.
3. Environment variables (Production, Preview and Development):

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_API_URL` | `https://daily-weather-api.onrender.com/api` |
| `NEXT_PUBLIC_SUPABASE_URL` | `https://xxxx.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | your anon/publishable key |

4. Deploy. Note your URL, e.g. `https://daily-weather-xyz.vercel.app`.

## 5. Close the loop (most common mistake)

1. Render → Environment → set `CORS_ALLOWED_ORIGINS` to your **exact** Vercel URL → save (auto-redeploys).
2. If the Vercel URL changed after the first deploy, update `NEXT_PUBLIC_API_URL` in Vercel and **redeploy**—environment changes require a rebuild.
3. Open the Vercel URL → **/login** → sign in with the observer account → the dashboard should load.

## 6. Post-deploy verification checklist

| Check | Expected |
|---|---|
| `GET /api/health/` | `200`, `mode: supabase` |
| Login with observer | Dashboard loads, sidebar menu visible |
| Submit valid reading | `201`, detail page shows success |
| Submit 90°C | `400`, temperature error visible |
| Submit duplicate station/hour | `400`, duplicate-hour error |
| Sort and paginate | Order changes, page navigation works |
| Supabase table editor | New row appears in `observations` |
| Non-observer account | `403`, workspace blocked |

Capture screenshots of these checks for your report.

## 7. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `DisallowedHost` / 400 | Hostname missing | Add Render hostname to `ALLOWED_HOSTS` |
| Browser CORS error | Origin mismatch | Set exact `https://` Vercel origin, no trailing slash |
| `401` on every call | Missing/expired token | Sign out and in; check Supabase URL/key pair |
| `403` | Role missing | Run the observer-role SQL, sign out/in |
| `503` auth unavailable | Backend cannot reach Supabase | Check `SUPABASE_URL`/`SUPABASE_ANON_KEY` and outbound access |
| 500 on first request | Free instance waking up | Retry after ~60s |
| `relation "stations" does not exist` | Migrations did not run | Check build logs; run `python manage.py migrate` in Render shell |
| Frontend stuck on "Cannot reach the Django API" | Wrong API URL or sleeping backend | Verify `NEXT_PUBLIC_API_URL`, open health URL |
| Vercel build fails at type check | Local `node_modules` committed | Remove it; Vercel installs dependencies itself |
| Login succeeds but page loops | Site URL/redirect not set | Update Supabase URL configuration |

## 8. Security rules

- Never commit `.env`, `.env.local`, `DATABASE_URL`, `DJANGO_SECRET_KEY` or a Supabase **service-role** key.
- Only the public anon/publishable key belongs in Vercel.
- Keep `DEBUG=false` and `WEATHER_DEMO_MODE=false` in production; the backend refuses to start if demo mode is enabled outside DEBUG.
- Authorization uses `app_metadata.role`, which users cannot edit.
- Direct browser access to Supabase tables is revoked; all data flows through Django.

## 9. Alternatives

- **Railway** or **Fly.io** instead of Render: use `backend/Procfile` and the same environment variables.
- **PythonAnywhere**: works for Django but requires manual WSGI configuration.
- **Vercel only**: possible only if you replace Django with Vercel serverless functions—this would no longer match the required Django tier, so do not do it for grading.

## 10. Honest status

Local demo, tests and production build were verified. Live Render/Vercel deployment, real Supabase migrations and real Supabase login were **not** executed in this workspace because no accounts or credentials were available. Complete the checklist above and record your own evidence before claiming a working deployment.
