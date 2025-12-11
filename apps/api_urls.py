"""
Main API URL configuration.
Aggregates all app-specific API endpoints.
"""
from django.urls import path, include

app_name = 'api'

urlpatterns = [
    # Authentication endpoints
    path('auth/', include('apps.User.urls')),
    
    # Patient management
    path('patients/', include('apps.Patient.api_urls')),
    
    # Medical records
    path('diseases/', include('apps.Disease.api_urls')),
    path('medications/', include('apps.Medication.api_urls')),
    path('allergies/', include('apps.Allergy.api_urls')),
    path('appointments/', include('apps.Appointment.api_urls')),
    path('operations/', include('apps.Operation.api_urls')),
]
