from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q, Avg
from apps.core.api_viewsets import PatientFilteredViewSet
from apps.Disease.models.disease import Disease
from apps.Disease.serializers import (
    DiseaseSerializer,
    DiseaseCreateUpdateSerializer,
    DiseaseListSerializer,
    DiseaseStatisticsSerializer
)


class DiseaseViewSet(PatientFilteredViewSet):
    """
    API ViewSet for Disease model.
    
    Endpoints:
    - GET /api/diseases/ - List all diseases
    - POST /api/diseases/ - Create a new disease
    - GET /api/diseases/{id}/ - Retrieve a disease
    - PUT /api/diseases/{id}/ - Update a disease
    - PATCH /api/diseases/{id}/ - Partially update a disease
    - DELETE /api/diseases/{id}/ - Delete a disease
    
    Custom actions:
    - GET /api/diseases/statistics/ - Get disease statistics
    - GET /api/diseases/hereditary/ - Get hereditary diseases
    - GET /api/diseases/by_patient/ - Get diseases grouped by patient
    
    Query parameters:
    - patient_id: Filter by patient ID
    - hereditary: Filter by hereditary status (y/n)
    - search: Search in disease name
    """
    queryset = Disease.objects.select_related('patient', 'patient__user').prefetch_related('medications').all()
    search_fields = ['disease', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['disease_start_date', 'disease', 'patient__user__first_name']
    ordering = ['-disease_start_date']
    
    serializer_classes = {
        'list': DiseaseListSerializer,
        'create': DiseaseCreateUpdateSerializer,
        'update': DiseaseCreateUpdateSerializer,
        'partial_update': DiseaseCreateUpdateSerializer,
        'retrieve': DiseaseSerializer,
    }
    serializer_class = DiseaseSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by hereditary status
        hereditary = self.request.query_params.get('hereditary')
        if hereditary in ['y', 'n']:
            queryset = queryset.filter(hereditary=hereditary)
        
        # Filter by disease name
        disease_name = self.request.query_params.get('disease_name')
        if disease_name:
            queryset = queryset.filter(disease__icontains=disease_name)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(disease_start_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(disease_start_date__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get disease statistics.
        
        Returns aggregated data about diseases including:
        - Most common diseases
        - Hereditary vs non-hereditary count
        - Average medications per disease
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get disease counts
        disease_stats = queryset.values('disease').annotate(
            patient_count=Count('patient', distinct=True),
            hereditary_count=Count('id', filter=Q(hereditary='y')),
            non_hereditary_count=Count('id', filter=Q(hereditary='n')),
            avg_medications=Avg('medications__id')
        ).order_by('-patient_count')[:10]
        
        # Overall statistics
        total_stats = {
            'total_diseases': queryset.count(),
            'unique_disease_types': queryset.values('disease').distinct().count(),
            'hereditary_diseases': queryset.filter(hereditary='y').count(),
            'non_hereditary_diseases': queryset.filter(hereditary='n').count(),
            'patients_with_diseases': queryset.values('patient').distinct().count(),
            'top_diseases': list(disease_stats)
        }
        
        return Response(total_stats)
    
    @action(detail=False, methods=['get'])
    def hereditary(self, request):
        """Get all hereditary diseases."""
        queryset = self.filter_queryset(self.get_queryset())
        hereditary_diseases = queryset.filter(hereditary='y')
        serializer = self.get_serializer(hereditary_diseases, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def medications(self, request, pk=None):
        """Get all medications for a specific disease."""
        disease = self.get_object()
        medications = disease.medications.all()
        from apps.Medication.serializers import MedicationListSerializer
        serializer = MedicationListSerializer(medications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_medication(self, request, pk=None):
        """Add a medication to a disease."""
        disease = self.get_object()
        medication_id = request.data.get('medication_id')
        
        if not medication_id:
            return Response(
                {'error': 'medication_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from apps.Medication.models.medication import Medication
            medication = Medication.objects.get(id=medication_id)
            disease.medications.add(medication)
            return Response({'message': 'Medication added successfully'})
        except Medication.DoesNotExist:
            return Response(
                {'error': 'Medication not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def remove_medication(self, request, pk=None):
        """Remove a medication from a disease."""
        disease = self.get_object()
        medication_id = request.data.get('medication_id')
        
        if not medication_id:
            return Response(
                {'error': 'medication_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from apps.Medication.models.medication import Medication
            medication = Medication.objects.get(id=medication_id)
            disease.medications.remove(medication)
            return Response({'message': 'Medication removed successfully'})
        except Medication.DoesNotExist:
            return Response(
                {'error': 'Medication not found'},
                status=status.HTTP_404_NOT_FOUND
            )
