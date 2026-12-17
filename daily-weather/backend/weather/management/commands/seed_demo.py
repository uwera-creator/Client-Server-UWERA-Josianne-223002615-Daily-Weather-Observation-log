# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from weather.models import Station, Observation
class Command(BaseCommand):
    help = 'Insert 3 example stations and 10 fictional observations; safe to rerun.'
    @transaction.atomic
    def handle(self, *args, **options):
        stations = [Station.objects.get_or_create(name=name, district=district)[0] for name, district in [
            ('Central Station', 'North District'), ('Riverside Station', 'East District'), ('Hilltop Station', 'West District')]]
        start = datetime(2026, 11, 30, 20, tzinfo=timezone.utc)
        for i in range(10):
            stamp = start + timedelta(hours=i)
            Observation.objects.get_or_create(station=stations[i % 3], observed_hour=stamp, defaults={
                'temp_c': Decimal('22') + Decimal(i) / 2,
                'rain_mm': Decimal(i % 4), 'observed_at': stamp})
        self.stdout.write(self.style.SUCCESS('Seed ready: 3 sample stations, 10 fictional observations.'))
