# apps/Patient/views.py
# This file is kept for future use
# All API views are in api_views.py
# Template views have been removed as this is an API-only backend

from django.shortcuts import render

def home_page(request):
    """Placeholder view for home page - to be replaced with frontend"""
    return render(request, 'home_page.html')

# Legacy views from views/ directory - kept for reference
# These were previously in views/patient.py

def register_patient(request):
    """Legacy registration view - use API endpoint /api/auth/register/ instead"""
    pass

def login(request):
    """Legacy login view - use API endpoint /api/auth/login/ instead"""
    pass

def view_profile(request, pk):
    """Legacy profile view - use API endpoint /api/patients/{id}/ instead"""
    pass

# Template views for future reference (if needed)
def patient_list(request):
    """Legacy patient list view - use API endpoint /api/patients/ instead"""
    from apps.Patient.models.patient import Patient
    patients = Patient.objects.select_related('user').all()
    return render(request, 'patient_list.html', {'patients': patients})

def patient_details(request, pk):
    """Legacy patient detail view - use API endpoint /api/patients/{id}/ instead"""
    from apps.Patient.models.patient import Patient
    from apps.Disease.models.disease import Disease
    from apps.Medication.models.medication import Medication
    from apps.Allergy.models.allergy import Allergy
    from apps.Operation.models.operation import Operation
    from apps.Appointment.models.appointment import Appointment
    
    patient = Patient.objects.select_related('user').get(id=pk)
    diseases = Disease.objects.filter(patient=patient)
    medications = Medication.objects.filter(patient=patient)
    allergies = Allergy.objects.filter(patient=patient)
    operations = Operation.objects.filter(patient=patient)
    appointments = Appointment.objects.filter(patient=patient)

    return render(request, 'patient_detail.html', {
        'patient': patient,
        'diseases': diseases,
        'medications': medications,
        'allergies': allergies,
        'operations': operations,
        'appointments': appointments
    })
