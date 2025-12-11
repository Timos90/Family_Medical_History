from django.urls import path
from .api_views import (
    PatientListCreateView,
    PatientRetrieveUpdateDestroyView,
    MyPatientProfileView,
    patient_statistics,
    patient_search
)

app_name = 'patient-api'

urlpatterns = [
    # Patient CRUD endpoints
    path('', PatientListCreateView.as_view(), name='patient-list-create'),
    path('<int:pk>/', PatientRetrieveUpdateDestroyView.as_view(), name='patient-detail'),
    
    # Current user's patient profile
    path('me/', MyPatientProfileView.as_view(), name='my-profile'),
    
    # Statistics and search
    path('statistics/', patient_statistics, name='patient-statistics'),
    path('search/', patient_search, name='patient-search'),
]
