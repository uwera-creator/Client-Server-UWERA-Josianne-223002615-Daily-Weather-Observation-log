# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from types import SimpleNamespace
import requests
from django.conf import settings
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed, APIException
from rest_framework.permissions import BasePermission

class AuthUnavailable(APIException):
    status_code = 503
    default_detail = 'Authentication service is unavailable. Please try again.'

class SupabaseAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        return 'Bearer'
    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if not header:
            if settings.WEATHER_DEMO_MODE and settings.DEBUG:
                return SimpleNamespace(id='local-demo', pk='local-demo', is_authenticated=True, role='observer'), None
            return None
        if len(header) != 2 or header[0].lower() != b'bearer':
            raise AuthenticationFailed('Use Authorization: Bearer <access-token>.')
        if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
            raise AuthUnavailable('Supabase authentication is not configured.')
        try:
            token = header[1].decode('ascii')
        except UnicodeDecodeError:
            raise AuthenticationFailed('Invalid access token.')
        try:
            response = requests.get(settings.SUPABASE_URL + '/auth/v1/user', headers={
                'Authorization': f'Bearer {token}', 'apikey': settings.SUPABASE_ANON_KEY,
            }, timeout=10)
        except requests.RequestException:
            raise AuthUnavailable()
        if response.status_code >= 500:
            raise AuthUnavailable()
        if response.status_code != 200:
            raise AuthenticationFailed('Your session has expired or is invalid. Log in again.')
        try:
            payload = response.json()
        except ValueError:
            raise AuthUnavailable()
        if not payload.get('id'):
            raise AuthenticationFailed('Invalid user session.')
        # Never trust user_metadata: users can change it themselves.
        role = payload.get('app_metadata', {}).get('role', '')
        return SimpleNamespace(id=payload['id'], pk=payload['id'], is_authenticated=True, role=role), token

class IsObserver(BasePermission):
    message = 'Only users with the observer role may access weather records.'
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'observer')
