# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from datetime import timezone
from rest_framework import serializers
from .models import Station, Observation

class StationSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=120, allow_blank=False)
    district = serializers.CharField(max_length=120, allow_blank=False)
    class Meta:
        model = Station
        fields = ['id', 'name', 'district']

class ObservationSerializer(serializers.ModelSerializer):
    station_id = serializers.PrimaryKeyRelatedField(source='station', queryset=Station.objects.all())
    station_name = serializers.CharField(source='station.name', read_only=True)
    district = serializers.CharField(source='station.district', read_only=True)
    class Meta:
        model = Observation
        fields = ['id', 'station_id', 'station_name', 'district', 'temp_c', 'rain_mm', 'observed_at']
    def validate(self, attrs):
        station = attrs.get('station', getattr(self.instance, 'station', None))
        stamp = attrs.get('observed_at', getattr(self.instance, 'observed_at', None))
        if station and stamp:
            hour = stamp.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
            matches = Observation.objects.filter(station=station, observed_hour=hour)
            if self.instance:
                matches = matches.exclude(pk=self.instance.pk)
            if matches.exists():
                raise serializers.ValidationError({'observed_at': 'Only one observation per station per UTC hour is allowed.'})
        return attrs
