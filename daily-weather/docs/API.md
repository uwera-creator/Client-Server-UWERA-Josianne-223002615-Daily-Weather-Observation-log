# Daily Weather API contract

Base: `http://127.0.0.1:8000/api` during local development. JSON requests and responses. All weather endpoints require an observer token in real mode. Health is public.

## Authentication

`Authorization: Bearer <Supabase access_token>`

Django verifies the token by requesting Supabase `/auth/v1/user`; it does not decode and trust an unverified JWT. The user's **app_metadata.role** must be `observer`. Missing or invalid token: **401**. Valid token but wrong/missing role: **403**. Auth service unavailable: **503**.

Local mode is explicitly unauthenticated demo access and only works when `DEBUG=true` and `WEATHER_DEMO_MODE=true`. It is not evidence that real Supabase login has been configured.

## Endpoints

| Method | Path | Description | Success |
|---|---|---|---|
| GET | `/health/` | Server status and demo/supabase mode | 200 |
| GET | `/me/` | Verified user ID and role | 200 |
| GET | `/stations/` | Paginated station list | 200 |
| POST | `/stations/` | Create station | 201 |
| GET | `/stations/{id}/` | Station detail | 200 |
| PATCH | `/stations/{id}/` | Update supplied fields | 200 |
| DELETE | `/stations/{id}/` | Delete station without readings | 204 |
| GET | `/observations/` | Paginated readings | 200 |
| POST | `/observations/` | Submit reading | 201 |
| GET | `/observations/{id}/` | Reading detail | 200 |
| PATCH | `/observations/{id}/` | Update supplied fields | 200 |
| DELETE | `/observations/{id}/` | Delete reading | 204 |
| GET | `/analytics/monthly-rainfall/` | Average rainfall grouped by UTC month | 200 |

Missing detail records return 404. Invalid fields, duplicate station-hour, protected station deletion and database conflicts return 400. DELETE returns no JSON body.

### Station request

```json
{"name":"Lakeside Station","district":"South District"}
```

Names and districts are nonblank, at most 120 characters. A name/district pair is unique.

### Observation request

```json
{"station_id":1,"temp_c":"24.50","rain_mm":"2.00","observed_at":"2026-12-16T09:10:00Z"}
```

Dates must be valid ISO-8601 datetimes. The browser converts its local datetime to UTC. The application stores timezone-aware datetimes. Naive API datetimes are interpreted as UTC by Django; send an explicit offset to avoid ambiguity.

### Observation response (201)

```json
{"id":11,"station_id":1,"station_name":"Central Station","district":"North District","temp_c":"24.50","rain_mm":"2.00","observed_at":"2026-12-16T09:10:00Z"}
```

### 90°C rejection (400)

```json
{"temp_c":["Ensure this value is less than or equal to 60."]}
```

### Duplicate UTC hour rejection (400)

```json
{"observed_at":["Only one observation per station per UTC hour is allowed."]}
```

### Pagination, filtering and sorting

`GET /observations/?station_id=1&page=1&page_size=10&ordering=-observed_at`

Returns `{count,next,previous,results}`. Default page size 20; max 100. Sort fields: observed_at, temp_c, rain_mm, id; prefix `-` for descending. The UI shows 10 rows per page. A nonexistent station filter returns an empty list; an invalid nonnumeric filter returns 400. Invalid page numbers return 404.

`GET /stations/?search=North&ordering=name&page_size=10`

Station search checks name and district. Sort fields: name, district, id.

### Analytics

`GET /analytics/monthly-rainfall/?station_id=1`

```json
[{"month":"2026-12","average_rain_mm":1.67,"observation_count":3}]
```

The metric is the arithmetic mean of rainfall **per observation** within each UTC month, not total rainfall and not an average per calendar day. Months without readings are omitted. The dashboard uses the latest available month's average and latest 100 readings for its selected station. No external forecast API is needed: this is an observation log, not a forecast service.
