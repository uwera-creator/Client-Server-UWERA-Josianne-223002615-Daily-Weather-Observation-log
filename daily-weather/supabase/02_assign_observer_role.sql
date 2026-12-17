-- Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
-- Project 105 - Daily Weather Observation Log
-- 1. Create an email/password user in Supabase Dashboard > Authentication > Users.
-- 2. Replace observer@example.com below with THAT user's email.
-- 3. Execute this in the Supabase SQL Editor as the project administrator.
UPDATE auth.users
SET raw_app_meta_data = coalesce(raw_app_meta_data, '{}'::jsonb) || '{"role":"observer"}'::jsonb
WHERE email = 'observer@example.com';
-- This preserves Supabase's provider metadata and assigns a server-controlled role.
-- Sign out and sign back in after role changes.
-- Never use user_metadata for authorization and never expose a service-role key.
