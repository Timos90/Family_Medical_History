from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q, Sum, Avg
from apps.core.api_viewsets import PatientFilteredViewSet
from apps.Medication.models.medication import Medication
from apps.Medication.serializers import (
    MedicationSerializer,
    MedicationCreateUpdateSerializer,
    MedicationListSerializer
)


class MedicationViewSet(PatientFilteredViewSet):
    """
    API ViewSet for Medication model.
    
    Endpoints:
    - GET /api/medications/ - List all medications
    - POST /api/medications/ - Create a new medication
    - GET /api/medications/{id}/ - Retrieve a medication
    - PUT /api/medications/{id}/ - Update a medication
    - PATCH /api/medications/{id}/ - Partially update a medication
    - DELETE /api/medications/{id}/ - Delete a medication
    
    Custom actions:
    - GET /api/medications/statistics/ - Get medication statistics
    - GET /api/medications/by_type/ - Get medications grouped by type
    - GET /api/medications/cost_analysis/ - Get cost analysis
    
    Query parameters:
    - patient_id: Filter by patient ID
    - medication_type: Filter by medication type
    - search: Search in medication name
    """
    queryset = Medication.objects.select_related('patient', 'patient__user').all()
    search_fields = ['medication_name', 'medication_type', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['medication_name', 'medication_costs', 'patient__user__first_name']
    ordering = ['medication_name']
    
    serializer_classes = {
        'list': MedicationListSerializer,
        'create': MedicationCreateUpdateSerializer,
        'update': MedicationCreateUpdateSerializer,
        'partial_update': MedicationCreateUpdateSerializer,
        'retrieve': MedicationSerializer,
    }
    serializer_class = MedicationSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by medication type
        medication_type = self.request.query_params.get('medication_type')
        if medication_type:
            queryset = queryset.filter(medication_type__icontains=medication_type)
        
        # Filter by medication name
        medication_name = self.request.query_params.get('medication_name')
        if medication_name:
            queryset = queryset.filter(medication_name__icontains=medication_name)
        
        # Filter by cost range
        min_cost = self.request.query_params.get('min_cost')
        max_cost = self.request.query_params.get('max_cost')
        if min_cost:
            queryset = queryset.filter(medication_costs__gte=min_cost)
        if max_cost:
            queryset = queryset.filter(medication_costs__lte=max_cost)
        
        # Filter by usage time
        when_to_use = self.request.query_params.get('when_to_use')
        if when_to_use in ['m', 'n']:
            queryset = queryset.filter(when_to_use__contains=when_to_use)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get medication statistics.
        
        Returns aggregated data about medications including:
        - Total medications
        - Average cost
        - Most common types
        - Usage patterns
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get medication type counts
        type_stats = queryset.values('medication_type').annotate(
            count=Count('id'),
            avg_cost=Avg('medication_costs'),
            total_cost=Sum('medication_costs')
        ).order_by('-count')[:10]
        
        # Usage pattern statistics
        morning_count = queryset.filter(when_to_use__contains='m').count()
        night_count = queryset.filter(when_to_use__contains='n').count()
        
        # Overall statistics
        total_stats = {
            'total_medications': queryset.count(),
            'unique_medication_names': queryset.values('medication_name').distinct().count(),
            'average_cost': queryset.aggregate(avg=Avg('medication_costs'))['avg'] or 0,
            'total_cost': queryset.aggregate(total=Sum('medication_costs'))['total'] or 0,
            'patients_with_medications': queryset.values('patient').distinct().count(),
            'usage_patterns': {
                'morning': morning_count,
                'night': night_count,
            },
            'top_medication_types': list(type_stats)
        }
        
        return Response(total_stats)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get medications grouped by type."""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Group by medication type
        grouped = {}
        for medication in queryset:
            med_type = medication.medication_type or 'Uncategorized'
            if med_type not in grouped:
                grouped[med_type] = []
            grouped[med_type].append({
                'id': medication.id,
                'name': medication.medication_name,
                'cost': medication.medication_costs,
                'patient_id': medication.patient.id if medication.patient else None
            })
        
        return Response(grouped)
    
    @action(detail=False, methods=['get'])
    def cost_analysis(self, request):
        """
        Get cost analysis for medications.
        
        Returns cost breakdown by various factors.
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Cost by patient
        patient_costs = queryset.values(
            'patient__id',
            'patient__user__username',
            'patient__user__first_name',
            'patient__user__last_name'
        ).annotate(
            total_cost=Sum('medication_costs'),
            medication_count=Count('id'),
            avg_cost_per_medication=Avg('medication_costs')
        ).order_by('-total_cost')[:10]
        
        # Cost by type
        type_costs = queryset.values('medication_type').annotate(
            total_cost=Sum('medication_costs'),
            count=Count('id'),
            avg_cost=Avg('medication_costs')
        ).order_by('-total_cost')
        
        return Response({
            'top_patients_by_cost': list(patient_costs),
            'cost_by_type': list(type_costs),
            'total_medication_cost': queryset.aggregate(total=Sum('medication_costs'))['total'] or 0,
            'average_medication_cost': queryset.aggregate(avg=Avg('medication_costs'))['avg'] or 0
        })
    
    @action(detail=False, methods=['get'])
    def search_by_name(self, request):
        """Search medications by name with autocomplete support."""
        query = request.query_params.get('q', '')
        if len(query) < 2:
            return Response({'results': []})
        
        medications = self.get_queryset().filter(
            medication_name__icontains=query
        ).values('id', 'medication_name', 'medication_type').distinct()[:20]
        
        return Response({'results': list(medications)})
