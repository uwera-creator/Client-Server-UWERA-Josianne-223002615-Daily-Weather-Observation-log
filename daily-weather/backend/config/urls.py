# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from django.urls import include, path
urlpatterns = [path('api/', include('weather.urls'))]
