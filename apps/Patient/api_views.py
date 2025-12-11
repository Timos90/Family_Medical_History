from rest_framework import generics, filters, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.db.models import Q
from apps.Patient.models.patient import Patient
from apps.Patient.serializers import (
    PatientSerializer,
    PatientCreateUpdateSerializer,
    PatientListSerializer,
    PatientDetailSerializer
)


class PatientListCreateView(generics.ListCreateAPIView):
    """
    API endpoint for listing all patients and creating new patients.
    
    GET /api/patients/
    - Returns list of all patients
    - Supports search by name, phone, city
    - Supports filtering by gender
    - Supports ordering by user__first_name, date_of_birth
    
    POST /api/patients/
    {
        "user_id": 1,  // or "username": "john_doe"
        "phone_number": "+1234567890",
        "date_of_birth": "1990-01-01",
        "current_city": "Berlin",
        "gender": "M"
    }
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__first_name', 'user__last_name', 'user__username', 'phone_number', 'current_city']
    ordering_fields = ['user__first_name', 'date_of_birth', 'current_city']
    ordering = ['user__first_name']
    
    def get_queryset(self):
        """Returns filtered queryset based on query parameters."""
        queryset = Patient.objects.select_related('user').all()
        
        # Filter by gender if provided
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # Filter by city if provided
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(current_city=city)
        
        return queryset
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return PatientCreateUpdateSerializer
        return PatientListSerializer
    
    def create(self, request, *args, **kwargs):
        """Creates a new patient record."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = serializer.save()
        
        # Return the created patient with full details
        response_serializer = PatientSerializer(patient)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class PatientRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for retrieving, updating, and deleting a specific patient.
    
    GET /api/patients/{id}/
    - Returns detailed information about a specific patient
    
    PUT/PATCH /api/patients/{id}/
    {
        "phone_number": "+1234567890",
        "date_of_birth": "1990-01-01",
        "current_city": "Berlin",
        "gender": "M"
    }
    
    DELETE /api/patients/{id}/
    - Deletes the patient record
    """
    queryset = Patient.objects.select_related('user').all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on request method."""
        if self.request.method == 'GET':
            return PatientDetailSerializer
        return PatientCreateUpdateSerializer
    
    def update(self, request, *args, **kwargs):
        """Updates a patient record."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        patient = serializer.save()
        
        # Return the updated patient with full details
        response_serializer = PatientSerializer(patient)
        return Response(response_serializer.data)


class MyPatientProfileView(generics.RetrieveUpdateAPIView):
    """
    API endpoint for authenticated users to view and update their own patient profile.
    
    GET /api/patients/me/
    - Returns the patient profile of the authenticated user
    
    PUT/PATCH /api/patients/me/
    {
        "phone_number": "+1234567890",
        "date_of_birth": "1990-01-01",
        "current_city": "Berlin",
        "gender": "M"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """Returns the patient profile of the authenticated user."""
        patient, created = Patient.objects.get_or_create(user=self.request.user)
        return patient
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on request method."""
        if self.request.method == 'GET':
            return PatientDetailSerializer
        return PatientCreateUpdateSerializer
    
    def update(self, request, *args, **kwargs):
        """Updates the authenticated user's patient profile."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Remove user-related fields from the data as they shouldn't be updated here
        data = request.data.copy()
        data.pop('user_id', None)
        data.pop('username', None)
        
        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        patient = serializer.save()
        
        # Return the updated patient with full details
        response_serializer = PatientDetailSerializer(patient)
        return Response(response_serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def patient_statistics(request):
    """
    API endpoint for getting overall patient statistics.
    
    GET /api/patients/statistics/
    
    Returns:
    {
        "total_patients": 100,
        "patients_by_gender": {"M": 60, "F": 40},
        "patients_by_city": {"Berlin": 50, "Amude": 50},
        "patients_with_diseases": 30,
        "patients_with_allergies": 25,
        "patients_with_medications": 40
    }
    """
    from apps.Disease.models.disease import Disease
    from apps.Allergy.models.allergy import Allergy
    from apps.Medication.models.medication import Medication
    
    patients = Patient.objects.all()
    
    # Calculate statistics
    stats = {
        'total_patients': patients.count(),
        'patients_by_gender': {
            'M': patients.filter(gender='M').count(),
            'F': patients.filter(gender='F').count(),
            'Not specified': patients.filter(gender__isnull=True).count()
        },
        'patients_by_city': {},
        'patients_with_diseases': Disease.objects.values('patient').distinct().count(),
        'patients_with_allergies': Allergy.objects.values('patient').distinct().count(),
        'patients_with_medications': Medication.objects.values('patient').distinct().count()
    }
    
    # Count patients by city
    for city_choice in Patient._meta.get_field('current_city').choices:
        city_code = city_choice[0]
        stats['patients_by_city'][city_code] = patients.filter(current_city=city_code).count()
    
    return Response(stats, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def patient_search(request):
    """
    API endpoint for advanced patient search.
    
    GET /api/patients/search/?q=john&has_diseases=true&has_allergies=false
    
    Query parameters:
    - q: Search term (searches in name, username, phone)
    - has_diseases: Filter patients with/without diseases (true/false)
    - has_allergies: Filter patients with/without allergies (true/false)
    - has_medications: Filter patients with/without medications (true/false)
    - min_age: Minimum age
    - max_age: Maximum age
    """
    queryset = Patient.objects.select_related('user').all()
    
    # Basic search
    search_term = request.query_params.get('q')
    if search_term:
        queryset = queryset.filter(
            Q(user__first_name__icontains=search_term) |
            Q(user__last_name__icontains=search_term) |
            Q(user__username__icontains=search_term) |
            Q(phone_number__icontains=search_term)
        )
    
    # Filter by medical records
    has_diseases = request.query_params.get('has_diseases')
    if has_diseases is not None:
        if has_diseases.lower() == 'true':
            queryset = queryset.filter(disease__isnull=False).distinct()
        else:
            queryset = queryset.filter(disease__isnull=True)
    
    has_allergies = request.query_params.get('has_allergies')
    if has_allergies is not None:
        if has_allergies.lower() == 'true':
            queryset = queryset.filter(allergy__isnull=False).distinct()
        else:
            queryset = queryset.filter(allergy__isnull=True)
    
    has_medications = request.query_params.get('has_medications')
    if has_medications is not None:
        if has_medications.lower() == 'true':
            queryset = queryset.filter(medication__isnull=False).distinct()
        else:
            queryset = queryset.filter(medication__isnull=True)
    
    # Filter by age
    from datetime import date, timedelta
    min_age = request.query_params.get('min_age')
    max_age = request.query_params.get('max_age')
    
    if min_age:
        max_birth_date = date.today() - timedelta(days=int(min_age) * 365)
        queryset = queryset.filter(date_of_birth__lte=max_birth_date)
    
    if max_age:
        min_birth_date = date.today() - timedelta(days=int(max_age) * 365)
        queryset = queryset.filter(date_of_birth__gte=min_birth_date)
    
    serializer = PatientListSerializer(queryset, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
