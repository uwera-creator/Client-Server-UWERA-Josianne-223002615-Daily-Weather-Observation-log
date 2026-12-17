# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from datetime import datetime, timezone
from unittest.mock import patch, Mock
from django.test import override_settings
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase
from .models import Station, Observation

@override_settings(DEBUG=True, WEATHER_DEMO_MODE=True)
class WeatherTests(APITestCase):
    def setUp(self):
        self.station = Station.objects.create(name='Test Station', district='Test District')
        self.payload = {'station_id': self.station.id, 'temp_c': '24.5', 'rain_mm': '2', 'observed_at': '2026-12-01T10:10:00Z'}
    def test_create(self):
        response = self.client.post('/api/observations/', self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Observation.objects.count(), 1)
    def test_reject_90(self):
        self.assertEqual(self.client.post('/api/observations/', {**self.payload, 'temp_c': '90'}).status_code, 400)
    def test_reject_negative_rain(self):
        self.assertEqual(self.client.post('/api/observations/', {**self.payload, 'rain_mm': '-1'}).status_code, 400)
    def test_duplicate_hour(self):
        self.client.post('/api/observations/', self.payload)
        response = self.client.post('/api/observations/', {**self.payload, 'observed_at': '2026-12-01T10:59:00Z'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('observed_at', response.data)
    def test_offsets_share_utc_hour(self):
        self.client.post('/api/observations/', self.payload)
        self.assertEqual(self.client.post('/api/observations/', {**self.payload, 'observed_at': '2026-12-01T12:30:00+02:00'}).status_code, 400)
    def test_next_hour_allowed(self):
        self.client.post('/api/observations/', self.payload)
        self.assertEqual(self.client.post('/api/observations/', {**self.payload, 'observed_at': '2026-12-01T11:00:00Z'}).status_code, 201)
    def test_missing_detail_404(self):
        self.assertEqual(self.client.get('/api/observations/999/').status_code, 404)
    def test_missing_fields(self):
        self.assertEqual(self.client.post('/api/observations/', {}).status_code, 400)
    def test_invalid_foreign_key(self):
        self.assertEqual(self.client.post('/api/observations/', {**self.payload, 'station_id': 999}).status_code, 400)
    def test_patch_and_delete(self):
        item = self.client.post('/api/observations/', self.payload).data['id']
        self.assertEqual(self.client.patch(f'/api/observations/{item}/', {'rain_mm': 3}).status_code, 200)
        self.assertEqual(self.client.delete(f'/api/observations/{item}/').status_code, 204)
    def test_patch_conflicting_hour(self):
        self.client.post('/api/observations/', self.payload)
        item = self.client.post('/api/observations/', {**self.payload, 'observed_at': '2026-12-01T11:00:00Z'}).data['id']
        self.assertEqual(self.client.patch(f'/api/observations/{item}/', {'observed_at': self.payload['observed_at']}).status_code, 400)
    def test_monthly_aggregate(self):
        self.client.post('/api/observations/', self.payload)
        self.client.post('/api/observations/', {**self.payload, 'rain_mm': 4, 'observed_at': '2026-12-01T11:00:00Z'})
        response = self.client.get('/api/analytics/monthly-rainfall/')
        self.assertEqual(response.data[0]['average_rain_mm'], 3)
        self.assertEqual(response.data[0]['observation_count'], 2)
    def test_pagination_and_sorting(self):
        self.client.post('/api/observations/', self.payload)
        self.client.post('/api/observations/', {**self.payload, 'temp_c': 10, 'observed_at': '2026-12-01T11:00:00Z'})
        response = self.client.get('/api/observations/?page_size=1&ordering=temp_c')
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(float(response.data['results'][0]['temp_c']), 10)
        self.assertIsNotNone(response.data['next'])
    def test_invalid_filter(self):
        self.assertEqual(self.client.get('/api/observations/?station_id=wrong').status_code, 400)
    def test_protect_station(self):
        self.client.post('/api/observations/', self.payload)
        self.assertEqual(self.client.delete(f'/api/stations/{self.station.id}/').status_code, 400)
    def test_station_crud(self):
        item = self.client.post('/api/stations/', {'name': 'New', 'district': 'West'}).data['id']
        self.assertEqual(self.client.patch(f'/api/stations/{item}/', {'district': 'East'}).status_code, 200)
        self.assertEqual(self.client.delete(f'/api/stations/{item}/').status_code, 204)
    def test_database_uniqueness(self):
        self.client.post('/api/observations/', self.payload)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Observation.objects.create(station=self.station, temp_c=20, rain_mm=0, observed_at=datetime(2026,12,1,10,50,tzinfo=timezone.utc))
    def test_health(self):
        self.assertEqual(self.client.get('/api/health/').status_code, 200)
    @override_settings(WEATHER_DEMO_MODE=False)
    def test_no_token(self):
        self.assertEqual(self.client.get('/api/observations/').status_code, 401)
    @override_settings(WEATHER_DEMO_MODE=False, SUPABASE_URL='https://example.supabase.co', SUPABASE_ANON_KEY='example')
    @patch('weather.authentication.requests.get')
    def test_wrong_role(self, get):
        get.return_value = Mock(status_code=200, json=lambda: {'id': 'user1', 'app_metadata': {'role': 'viewer'}, 'user_metadata': {'role': 'observer'}})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer test')
        self.assertEqual(self.client.get('/api/observations/').status_code, 403)
    @override_settings(WEATHER_DEMO_MODE=False, SUPABASE_URL='https://example.supabase.co', SUPABASE_ANON_KEY='example')
    @patch('weather.authentication.requests.get')
    def test_real_auth_observer(self, get):
        get.return_value = Mock(status_code=200, json=lambda: {'id': 'user1', 'app_metadata': {'role': 'observer'}})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer test')
        self.assertEqual(self.client.get('/api/me/').data['role'], 'observer')
    @override_settings(WEATHER_DEMO_MODE=False, SUPABASE_URL='https://example.supabase.co', SUPABASE_ANON_KEY='example')
    @patch('weather.authentication.requests.get')
    def test_invalid_token(self, get):
        get.return_value = Mock(status_code=401)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid')
        self.assertEqual(self.client.get('/api/observations/').status_code, 401)
