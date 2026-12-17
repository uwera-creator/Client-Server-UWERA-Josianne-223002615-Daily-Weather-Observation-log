# Project 105 — demo and submission notes

## 3-minute demonstration

1. Start both applications following the root README. Open the overview. Explain: Next.js is the browser client, Django validates HTTP requests, Supabase PostgreSQL stores data in real mode.
2. Choose a station. Show the temperature chart, monthly rainfall average and recent observation list. Explain that sample readings are fictional.
3. Open **Record reading** and submit a valid value such as 24.5°C and 2 mm. Choose a station/hour not already present. Show the success message and detail page. Expected API status: **201 Created**.
4. Open the browser Developer Tools > Network. Enable Preserve log. Record another reading and select the request ending `/api/observations/`. Show POST, request JSON, response JSON and the status code.
5. Submit **90°C**. The form intentionally does not block that range in the browser, so you can prove the **server** rejects it. Show **400 Bad Request** and the field error.
6. Submit another reading within an already recorded station/hour. Show the **400** duplicate-hour error. Different time zones referring to the same UTC hour also conflict.
7. Demonstrate sorting and pagination in the observation log. Open a reading's details and, if desired, delete it.
8. In real mode, show Supabase Authentication and the `stations` / `observations` tables. The browser sends weather requests to Django, not directly to Supabase's database REST API.

## Required checkpoint answer

When the observer clicks Save, the browser converts its local datetime to an ISO timestamp and sends a JSON POST to Django. In real mode it includes a Supabase access token. Django checks the token with Supabase Auth and requires the observer role. Django validates station, temperature, rainfall and uniqueness of the station's UTC hour. It writes the record through its ORM to Supabase PostgreSQL. The database enforces foreign keys, NOT NULL, check constraints and a unique station/hour constraint. Django responds with 201 and the saved record; Next.js navigates to the detail page and shows success. A 90°C reading returns 400 and is not saved. Missing/invalid auth is 401, wrong role is 403, missing record is 404.

Why server validation? Browser validation can be bypassed by curl or altered JavaScript. Django and database constraints protect the stored records regardless of the client.

## 10-minute bug bash (do not claim unperformed partner testing)

Swap the project with a classmate. Ask them to file three real issues using this template. If no issues are found, record the tested scenarios and outcome; do not invent bugs.

| Bug | Steps to repeat | Expected | Actual | Severity | Fix/retest |
|---|---|---|---|---|---|
| 1 | Fill in during class | | | | |
| 2 | Fill in during class | | | | |
| 3 | Fill in during class | | | | |

Suggested scenarios: stop Django then reload; empty station list; create 90°C; submit duplicate hour; invalid login; filter a station with no readings; delete a station with existing observations.

## Network evidence worksheet

| Action | Method | URL | Expected status | Actual status / response |
|---|---|---|---|---|
| Valid reading | POST | `/api/observations/` | 201 | Capture from Network |
| 90°C | POST | `/api/observations/` | 400 | Capture field error |
| Duplicate hour | POST | `/api/observations/` | 400 | Capture duplicate error |
| Monthly rainfall | GET | `/api/analytics/monthly-rainfall/` | 200 | Capture aggregate JSON |

## Submission checklist

- [ ] Add your name, student ID, class and submission date to the report if required.
- [ ] Run local demo and understand the architecture.
- [ ] For required live integration, configure your own Supabase project and observer account.
- [ ] Capture screenshots of overview, valid save and 90°C rejection.
- [ ] Capture Network evidence and Supabase table evidence in real mode.
- [ ] Run `python manage.py test weather` and `npm run build`.
- [ ] Submit source ZIP, report and evidence as your instructor requires.
- [ ] Do not submit passwords, `.env`, `.env.local`, database connection strings or service-role keys.
- [ ] Review your course's rules for AI-assisted work and disclose assistance where required.

The included automated test results are real local runs. Real Supabase login/hosting require the student's credentials and have not been exercised in this workspace. Deployment is not claimed. No external weather data is imported.
