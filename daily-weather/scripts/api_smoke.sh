#!/usr/bin/env bash
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:8000/api}"
# Use a fresh, unused hour each run; real mode: export TOKEN='<Supabase access token>'.
STAMP="${STAMP:-2026-12-16T09:10:00Z}"
STATION_ID="${STATION_ID:-1}"
AUTH=()
if [[ -n "${TOKEN:-}" ]]; then AUTH=(-H "Authorization: Bearer $TOKEN"); fi
printf '\n1. Success — expected 201 (choose an unused station/hour)\n'
curl -sS -i "${AUTH[@]}" -H 'Content-Type: application/json' -X POST "$BASE/observations/" -d "{\"station_id\":$STATION_ID,\"temp_c\":24.5,\"rain_mm\":2,\"observed_at\":\"$STAMP\"}"
printf '\n2. 90 C — expected 400\n'
curl -sS -i "${AUTH[@]}" -H 'Content-Type: application/json' -X POST "$BASE/observations/" -d "{\"station_id\":$STATION_ID,\"temp_c\":90,\"rain_mm\":2,\"observed_at\":\"$STAMP\"}"
printf '\n3. Duplicate hour — expected 400\n'
curl -sS -i "${AUTH[@]}" -H 'Content-Type: application/json' -X POST "$BASE/observations/" -d "{\"station_id\":$STATION_ID,\"temp_c\":25,\"rain_mm\":1,\"observed_at\":\"$STAMP\"}"
printf '\n'
