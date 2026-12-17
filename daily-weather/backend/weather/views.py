# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
from django.db import IntegrityError, transaction
from django.db.models import Avg, Count
from django.db.models.functions import TruncMonth
from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError
from .models import Station, Observation
from .serializers import StationSerializer, ObservationSerializer

class SafeWritesMixin:
    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise ValidationError({'detail': 'A conflicting record already exists or a database rule was violated.'})
    def perform_update(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise ValidationError({'detail': 'A conflicting record already exists or a database rule was violated.'})

class StationViewSet(SafeWritesMixin, viewsets.ModelViewSet):
    queryset = Station.objects.all()
    serializer_class = StationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'district']
    ordering_fields = ['name', 'district', 'id']
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({'detail': 'Delete the station observations first.'}, status=status.HTTP_400_BAD_REQUEST)

class ObservationViewSet(SafeWritesMixin, viewsets.ModelViewSet):
    queryset = Observation.objects.select_related('station').all()
    serializer_class = ObservationSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['observed_at', 'temp_c', 'rain_mm', 'id']
    def get_queryset(self):
        query = super().get_queryset()
        station = self.request.query_params.get('station_id')
        if station:
            if not station.isdigit() or int(station) < 1:
                raise ValidationError({'station_id': 'Use a positive station ID.'})
            query = query.filter(station_id=int(station))
        return query

@api_view(['GET'])
def monthly_rainfall(request):
    query = Observation.objects.all()
    station = request.query_params.get('station_id')
    if station:
        if not station.isdigit() or int(station) < 1:
            raise ValidationError({'station_id': 'Use a positive station ID.'})
        query = query.filter(station_id=int(station))
    data = query.annotate(month=TruncMonth('observed_at')).values('month').annotate(
        average_rain_mm=Avg('rain_mm'), observation_count=Count('id')
    ).order_by('month')
    return Response([{'month': row['month'].strftime('%Y-%m'),
        'average_rain_mm': round(float(row['average_rain_mm']), 2),
        'observation_count': row['observation_count']} for row in data])

@api_view(['GET'])
def me(request):
    return Response({'id': request.user.id, 'role': request.user.role})

@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    from django.conf import settings
    return Response({'status': 'ok', 'mode': 'demo' if settings.WEATHER_DEMO_MODE else 'supabase'})
