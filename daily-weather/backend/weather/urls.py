from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StationViewSet, ObservationViewSet, monthly_rainfall, me, health
router = DefaultRouter()
router.register('stations', StationViewSet)
router.register('observations', ObservationViewSet)
urlpatterns = [path('health/', health), path('me/', me), path('analytics/monthly-rainfall/', monthly_rainfall), path('', include(router.urls))]
