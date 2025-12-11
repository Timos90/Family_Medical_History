from django.urls import path
from rest_framework.routers import DefaultRouter
from .api_views import AllergyViewSet

app_name = 'allergy-api'

router = DefaultRouter()
router.register(r'', AllergyViewSet, basename='allergy')

urlpatterns = router.urls
