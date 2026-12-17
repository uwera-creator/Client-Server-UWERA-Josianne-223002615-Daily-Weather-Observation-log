// Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
// Project 105 - Daily Weather Observation Log
import { createClient } from '@supabase/supabase-js';
export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api';
const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
export const supabase = url && key ? createClient(url, key) : null;
export type Station = {id: number; name: string; district: string};
export type Observation = {id: number; station_id: number; station_name: string; district: string; temp_c: string; rain_mm: string; observed_at: string};
export type Page<T> = {count: number; next: string | null; previous: string | null; results: T[]};
export type RainMonth = {month: string; average_rain_mm: number; observation_count: number};
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const session = supabase ? (await supabase.auth.getSession()).data.session : null;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(API_URL + path, {...options, signal: controller.signal, headers: {
      'Content-Type': 'application/json', ...(session ? {Authorization: `Bearer ${session.access_token}`} : {}), ...options.headers,
    }});
    if (!response.ok) {
      const body = await response.json().catch(() => ({detail: 'Request failed.'}));
      const message = Object.entries(body).map(([field, value]) => `${field === 'detail' ? '' : field + ': '}${Array.isArray(value) ? value.join(' ') : String(value)}`).join(' ');
      throw new Error(`${response.status} — ${message}`);
    }
    return response.status === 204 ? undefined as T : await response.json();
  } catch (error) {
    if (error instanceof TypeError) throw new Error('Cannot reach the Django API. Start the backend and check the API address.');
    if (error instanceof DOMException && error.name === 'AbortError') throw new Error('Request timed out. Please try again.');
    throw error;
  } finally {clearTimeout(timeout);}
}
