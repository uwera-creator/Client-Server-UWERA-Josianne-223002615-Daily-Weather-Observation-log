# Daily Weather Observation Log
## Client–Server Project 105

**Student name:** UWERA Josiane  
**Student ID:** 223002615  
**Course/class:** ____________________  
**Submission date:** ____________________

© 2026 UWERA Josiane · 223002615. All rights reserved.

## 1. Problem and objective

Weather observations are difficult to compare when they are recorded on paper or in separate files. This application gives observers a central log of station temperatures, rainfall and observation times. It supports reviewing individual records, visualizing temperature changes and summarizing monthly rainfall.

The project implements topic 105 in the supplied Client–Server Project Topics sheet. It is a basic Social Impact project with the user role `observer`. It records observations supplied by users; it is not a live forecasting application.

## 2. Architecture

```text
Next.js browser client
   | weather HTTP requests + bearer access token
   v
Django REST API ------ token verification ------> Supabase Auth
   |
   | Django ORM / private PostgreSQL connection
   v
Supabase PostgreSQL: stations, observations
```

For a credential-free demonstration only, Django uses a local SQLite database and explicit demo authentication. The production integration code uses Supabase Auth and a server-side Supabase PostgreSQL connection. Database credentials remain in Django's private environment; the frontend uses only the public Supabase URL and anon/publishable client key.

## 3. Database design

| Table | Field | Type / rule |
|---|---|---|
| stations | id | Big integer primary key |
| stations | name | Required varchar(120) |
| stations | district | Required varchar(120) |
| observations | id | Big integer primary key |
| observations | station_id | Required foreign key; protected station deletion |
| observations | temp_c | Required decimal(5,2), −60 ≤ value ≤ 60 |
| observations | rain_mm | Required decimal(7,2), nonnegative |
| observations | observed_at | Required timezone-aware timestamp |
| observations | observed_hour | Required derived UTC hour; not writable in API |

A station has many observations. There is a unique `(station_id, observed_hour)` constraint. The name/district pair for stations is also unique. Django migrations create the schema. Ten fictional observations across three stations are inserted by the idempotent seed command. Supabase SQL hardening adds row-level security, denies direct browser database access and normalizes hours for direct SQL writes.

Temperature range is a documented project design decision: the assignment says a sane range but does not prescribe exact limits. −60°C to 60°C supports ordinary field readings and explicitly rejects the required 90°C test. Rainfall is a per-reading measured amount in millimetres; there is no implicit assumption that observations occur at exactly hourly intervals.

## 4. Server implementation

The API uses Django REST Framework model serializers and viewsets. It provides GET, POST, PATCH and DELETE for stations and observations, including detail endpoints. Validation errors return 400 and missing detail records return 404. Protected station deletion returns 400 with instructions to remove associated observations first.

Hourly uniqueness is validated before saving for a clear message and protected by a database unique constraint for simultaneous submissions. Integrity errors are caught inside atomic transactions and converted to 400 responses. Timestamps with different offsets are normalized to the same UTC hour.

The rainfall analytics endpoint uses SQL aggregation via Django's ORM: group by UTC month, compute AVG(rain_mm) and COUNT(id), and return chronological results. A matching SQL view is provided as the aggregate exercise. The displayed average is per observation, not the sum of rain and not a daily mean.

## 5. Client implementation

The Next.js frontend includes:

- Overview with monitoring-station selector, latest temperature/rainfall, monthly mean and observation count.
- SVG temperature line chart showing the selected station's latest 100 readings in chronological order, with point tooltips.
- Paginated observation list with station filter and date/temperature/rainfall sorting.
- Create-reading form that converts local datetimes to UTC and displays Django field errors.
- Individual reading detail page and deletion action.
- Station directory and station-create form.
- Supabase email/password login and observer-specific navigation.
- Loading, empty, network-error and successful-save states.
- Responsive layouts for desktop and narrow screens.

Chart data is limited and labelled rather than suggesting it represents an unlimited history. Stations in selection controls are limited to the first 100 (appropriate for this basic project); the station directory itself is paginated. Supporting very large station networks would require searchable asynchronous selection.

## 6. Login and authorization

Supabase authenticates email/password users. The browser sends the access token to Django. Django verifies it against Supabase's user endpoint and uses `app_metadata.role` for authorization. It does not trust user-editable metadata. Only observers can access the weather endpoints and receive workspace menu links. Production demo access is blocked: the backend refuses to start if demo mode is enabled while DEBUG is false.

## 7. Validation and testing

Included Django tests cover valid creation, 90°C rejection, negative rainfall, duplicate station/hour, UTC-offset equivalence, next-hour success, missing fields, invalid station ID, 404 detail response, PATCH/DELETE, conflicting update, protected station deletion, station CRUD, SQL uniqueness, aggregation, filtering, sorting, pagination, health, missing auth, invalid tokens, wrong role and verified observer access. Auth verification is mocked for automated tests; this checks authorization logic without claiming to have connected to an actual Supabase account.

The project also includes three curl scenarios: successful creation, invalid temperature and duplicate hour. Browser-level checks and exact build/test results are documented separately in `VERIFICATION.md`.

## 8. Requirement mapping

| Supplied task | Implementation evidence |
|---|---|
| stations and observations, keys/FKs/NOT NULL | Django models and initial migration |
| 10 sample rows | `seed_demo` creates 10 fictional observations |
| SQL aggregate | Monthly AVG endpoint and Supabase SQL view |
| Main table GET/POST, PATCH/DELETE | DRF routers and viewsets |
| Sane temperature and one per hour | Serializer validators and DB constraints |
| 400 for bad input and 404 for missing records | Tests and API error handling |
| Average rainfall per month | `/api/analytics/monthly-rainfall/` |
| List/create/detail pages | Next.js observation routes |
| Temperature line chart | SVG chart component |
| Loading/empty/error states | Page state handling and API timeout/error messages |
| Supabase login, observer menu | Login page, verified role, workspace shell |
| Bug bash and Network hunt | `DEMO_AND_SUBMISSION.md` worksheets |
| Enter 90°C break-it test | Server-side rejection shown in form and tested |
| Trace observer submits reading | Demo checkpoint answer |
| Sorting and pagination | API ordering/pagination and list controls |
| Three curl commands | `scripts/api_smoke.sh`, `API.md` and README |

## 9. Limitations and conclusion

The source package is built and locally tested. Live Supabase integration requires the student's own database URL, public project key and user account. No live deployment or actual Supabase login test is claimed. The database-wide observation log is shared by observers, as the assignment specifies no per-user ownership field. Future improvements could add exports, indexed date-range filtering, edit forms, individual record ownership and a richer station selector.

The application demonstrates a complete client–server flow: browser interaction, server authorization and validation, persistent relational storage, aggregated analytics and a clear response back to the user.
