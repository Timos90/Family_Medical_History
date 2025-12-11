from django.urls import path
from rest_framework.routers import DefaultRouter
from .api_views import MedicationViewSet

app_name = 'medication-api'

router = DefaultRouter()
router.register(r'', MedicationViewSet, basename='medication')

urlpatterns = router.urls
