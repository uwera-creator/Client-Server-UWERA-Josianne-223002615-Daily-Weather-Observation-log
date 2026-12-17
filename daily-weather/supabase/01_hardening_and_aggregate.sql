-- Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
-- Project 105 - Daily Weather Observation Log
-- RUN AFTER: python manage.py migrate (with DATABASE_URL pointing to Supabase).
-- Schema comes from backend/weather/migrations/0001_initial.py.
-- This script hardens direct REST access and ensures hour normalization for SQL writes.
BEGIN;
ALTER TABLE public.stations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.observations ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE public.stations, public.observations FROM anon, authenticated;
-- No client-facing RLS policies are intentionally created.
-- Browser -> Django API -> privileged server-side DB connection.
-- Django verifies Supabase access tokens and the app_metadata observer role.
CREATE OR REPLACE FUNCTION public.normalize_observation_hour()
RETURNS trigger LANGUAGE plpgsql SET search_path = public AS $$
BEGIN
    NEW.observed_hour := date_trunc('hour', NEW.observed_at AT TIME ZONE 'UTC') AT TIME ZONE 'UTC';
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS normalize_observation_hour_trigger ON public.observations;
CREATE TRIGGER normalize_observation_hour_trigger
BEFORE INSERT OR UPDATE ON public.observations
FOR EACH ROW EXECUTE FUNCTION public.normalize_observation_hour();
CREATE OR REPLACE VIEW public.monthly_rainfall AS
SELECT date_trunc('month', observed_at AT TIME ZONE 'UTC')::date AS month,
       round(avg(rain_mm), 2) AS average_rain_mm,
       count(*) AS observation_count
FROM public.observations
GROUP BY 1;
REVOKE ALL ON TABLE public.monthly_rainfall FROM anon, authenticated;
COMMIT;
-- Exercise: SELECT * FROM public.monthly_rainfall ORDER BY month;
-- Per-station aggregate:
-- SELECT station_id, date_trunc('month', observed_at AT TIME ZONE 'UTC') AS month,
--        round(avg(rain_mm), 2), count(*) FROM public.observations GROUP BY 1, 2;
