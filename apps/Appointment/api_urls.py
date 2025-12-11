from django.urls import path
from rest_framework.routers import DefaultRouter
from .api_views import AppointmentViewSet

app_name = 'appointment-api'

router = DefaultRouter()
router.register(r'', AppointmentViewSet, basename='appointment')

urlpatterns = router.urls
