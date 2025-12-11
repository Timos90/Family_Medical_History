from django.urls import path
from rest_framework.routers import DefaultRouter
from .api_views import OperationViewSet

app_name = 'operation-api'

router = DefaultRouter()
router.register(r'', OperationViewSet, basename='operation')

urlpatterns = router.urls
