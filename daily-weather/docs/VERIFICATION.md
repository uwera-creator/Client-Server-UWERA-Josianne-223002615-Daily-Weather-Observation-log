# Local verification results

Verified on 16 December 2026. All example readings are fictional.

## Automated backend checks

- Django test suite: **22 tests passed**, no failures, no system-check issues.
- Database migrations: applied successfully to the local SQLite database.
- Idempotent seed: 3 stations and 10 observations created.
- Successful submission: **201 Created**.
- 90°C submission: **400 Bad Request**; temperature field error.
- Duplicate station/hour submission: **400 Bad Request**; duplicate-hour error.
- Missing detail: 404; missing token: 401; wrong role: 403 (auth mocked).

## Frontend build

Next.js **14.2.35** production build completed successfully, including TypeScript checks and static page generation. Verified routes: overview, login, observation list, create, dynamic detail and station directory.

## Browser checks

Chromium checks passed for:

- Overview, observation list, reading form, station directory and demo login screen.
- 90°C entered in the actual browser form, returning 400 and a visible server error.
- Valid reading entered in the browser, returning 201 and navigating to detail/success.
- Second reading in the same station/hour returning 400.
- Temperature sort selector producing ascending API results.
- Mobile overview at 390px without body-level horizontal overflow. The chart scrolls horizontally on narrow screens to preserve readable labels.
- No uncaught JavaScript errors during the checks.
- The detail screenshot was captured after the record content finished loading.

The included screenshots are actual local demo captures. The detail screenshot shows an additional fictional reading created during testing and removed after verification. Screenshot IDs and timestamps are examples, not live weather measurements.

## Curl stretch goal

The included three-command Bash script was executed against the running API. Observed HTTP statuses in order: **201, 400, 400**. Test records were removed afterward, retaining the original ten seeded readings.

## Limits of verification

No real Supabase account, project URL, database password or observer login was supplied. Consequently:

- Supabase schema/hardening SQL is provided but was not run against a live Supabase database.
- Real email/password login, real token verification and hosted deployment were not exercised.
- Auth logic is covered with mocked Supabase responses; local browser tests used explicit demo mode.
- Partner bug-bash and the student's own Network/Supabase evidence remain to be completed.

Do not describe the local demo as a deployed or live-Supabase-tested application. Follow the README to configure and test the real integration on your own account.
