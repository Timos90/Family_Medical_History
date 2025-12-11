from django.urls import path
from rest_framework.routers import DefaultRouter
from .api_views import DiseaseViewSet

app_name = 'disease-api'

router = DefaultRouter()
router.register(r'', DiseaseViewSet, basename='disease')

urlpatterns = router.urls
