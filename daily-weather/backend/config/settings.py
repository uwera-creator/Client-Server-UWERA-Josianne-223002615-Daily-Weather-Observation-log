import os
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
APP_OWNER = 'UWERA Josiane (223002615)'
APP_COPYRIGHT = 'Copyright (c) 2026 UWERA Josiane (223002615). All rights reserved.'
load_dotenv(BASE_DIR / '.env')
DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError('Set DJANGO_SECRET_KEY before starting in production.')
    SECRET_KEY = 'local-development-only-not-for-production'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
INSTALLED_APPS = ['django.contrib.auth', 'django.contrib.contenttypes', 'rest_framework', 'corsheaders', 'weather']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'corsheaders.middleware.CorsMiddleware', 'django.middleware.common.CommonMiddleware']
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
DATABASES = {'default': dj_database_url.config(default='sqlite:///' + str(BASE_DIR / 'db.sqlite3'), conn_max_age=60)}
CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000').split(',')
USE_TZ = True
TIME_ZONE = 'UTC'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
SUPABASE_URL = os.getenv('SUPABASE_URL', '').rstrip('/')
SUPABASE_ANON_KEY = os.getenv('SUPABASE_ANON_KEY', '')
WEATHER_DEMO_MODE = os.getenv('WEATHER_DEMO_MODE', 'false').lower() == 'true'
if WEATHER_DEMO_MODE and not DEBUG:
    raise RuntimeError('Demo authentication is permitted only with DEBUG=true.')
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ['weather.authentication.SupabaseAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['weather.authentication.IsObserver'],
    'DEFAULT_PAGINATION_CLASS': 'weather.pagination.WeatherPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.AnonRateThrottle', 'rest_framework.throttling.UserRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'anon': '60/min', 'user': '300/min'},
}
SECURE_CONTENT_TYPE_NOSNIFF = True
