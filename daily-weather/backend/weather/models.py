# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import timezone

class Station(models.Model):
    name = models.CharField(max_length=120)
    district = models.CharField(max_length=120)
    class Meta:
        db_table = 'stations'
        ordering = ['name', 'id']
        constraints = [models.UniqueConstraint(fields=['name', 'district'], name='unique_station_name_district')]
    def __str__(self):
        return f'{self.name} ({self.district})'

class Observation(models.Model):
    station = models.ForeignKey(Station, on_delete=models.PROTECT, related_name='observations')
    temp_c = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(-60), MaxValueValidator(60)])
    rain_mm = models.DecimalField(max_digits=7, decimal_places=2, validators=[MinValueValidator(0)])
    observed_at = models.DateTimeField()
    observed_hour = models.DateTimeField(editable=False)
    class Meta:
        db_table = 'observations'
        ordering = ['-observed_at', '-id']
        constraints = [
            models.UniqueConstraint(fields=['station', 'observed_hour'], name='one_observation_per_station_hour'),
            models.CheckConstraint(condition=models.Q(temp_c__gte=-60, temp_c__lte=60), name='temperature_sane_range'),
            models.CheckConstraint(condition=models.Q(rain_mm__gte=0), name='rainfall_nonnegative'),
        ]
    def save(self, *args, **kwargs):
        self.observed_hour = self.observed_at.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
        super().save(*args, **kwargs)
