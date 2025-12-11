from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from apps.core.api_viewsets import PatientFilteredViewSet
from apps.Allergy.models.allergy import Allergy
from apps.Allergy.serializers import (
    AllergySerializer,
    AllergyCreateUpdateSerializer,
    AllergyListSerializer
)


class AllergyViewSet(PatientFilteredViewSet):
    """
    API ViewSet for Allergy model.
    
    Endpoints:
    - GET /api/allergies/ - List all allergies
    - POST /api/allergies/ - Create a new allergy
    - GET /api/allergies/{id}/ - Retrieve an allergy
    - PUT /api/allergies/{id}/ - Update an allergy
    - PATCH /api/allergies/{id}/ - Partially update an allergy
    - DELETE /api/allergies/{id}/ - Delete an allergy
    
    Custom actions:
    - GET /api/allergies/statistics/ - Get allergy statistics
    - GET /api/allergies/hereditary/ - Get hereditary allergies
    - GET /api/allergies/seasonal/ - Get seasonal allergies
    
    Query parameters:
    - patient_id: Filter by patient ID
    - hereditary: Filter by hereditary status (y/n)
    - seasonal: Filter by seasonal status (y/n)
    - which_season: Filter by season (s/w/a/sp)
    - search: Search in allergy type and causes
    """
    queryset = Allergy.objects.select_related('patient', 'patient__user').prefetch_related('medications').all()
    search_fields = ['allergy_type', 'causes', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['allergy_type', 'patient__user__first_name']
    ordering = ['allergy_type']
    
    serializer_classes = {
        'list': AllergyListSerializer,
        'create': AllergyCreateUpdateSerializer,
        'update': AllergyCreateUpdateSerializer,
        'partial_update': AllergyCreateUpdateSerializer,
        'retrieve': AllergySerializer,
    }
    serializer_class = AllergySerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by hereditary status
        hereditary = self.request.query_params.get('hereditary')
        if hereditary in ['y', 'n']:
            queryset = queryset.filter(hereditary=hereditary)
        
        # Filter by seasonal status
        seasonal = self.request.query_params.get('seasonal')
        if seasonal in ['y', 'n']:
            queryset = queryset.filter(seasonal=seasonal)
        
        # Filter by season
        which_season = self.request.query_params.get('which_season')
        if which_season in ['s', 'w', 'a', 'sp']:
            queryset = queryset.filter(which_season=which_season)
        
        # Filter by allergy type
        allergy_type = self.request.query_params.get('allergy_type')
        if allergy_type:
            queryset = queryset.filter(allergy_type__icontains=allergy_type)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get allergy statistics.
        
        Returns aggregated data about allergies including:
        - Total allergies
        - Hereditary vs non-hereditary
        - Seasonal distribution
        - Most common allergy types
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get allergy type counts
        type_stats = queryset.values('allergy_type').annotate(
            count=Count('id'),
            hereditary_count=Count('id', filter=Q(hereditary='y')),
            seasonal_count=Count('id', filter=Q(seasonal='y'))
        ).order_by('-count')[:10]
        
        # Season distribution
        season_stats = queryset.filter(seasonal='y').values('which_season').annotate(
            count=Count('id')
        )
        
        season_map = {
            's': 'Summer',
            'w': 'Winter',
            'a': 'Autumn',
            'sp': 'Spring'
        }
        season_distribution = {
            season_map.get(s['which_season'], s['which_season']): s['count']
            for s in season_stats
        }
        
        # Overall statistics
        total_stats = {
            'total_allergies': queryset.count(),
            'unique_allergy_types': queryset.values('allergy_type').distinct().count(),
            'hereditary_allergies': queryset.filter(hereditary='y').count(),
            'non_hereditary_allergies': queryset.filter(hereditary='n').count(),
            'seasonal_allergies': queryset.filter(seasonal='y').count(),
            'non_seasonal_allergies': queryset.filter(seasonal='n').count(),
            'patients_with_allergies': queryset.values('patient').distinct().count(),
            'season_distribution': season_distribution,
            'top_allergy_types': list(type_stats)
        }
        
        return Response(total_stats)
    
    @action(detail=False, methods=['get'])
    def hereditary(self, request):
        """Get all hereditary allergies."""
        queryset = self.filter_queryset(self.get_queryset())
        hereditary_allergies = queryset.filter(hereditary='y')
        serializer = self.get_serializer(hereditary_allergies, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def seasonal(self, request):
        """Get all seasonal allergies."""
        queryset = self.filter_queryset(self.get_queryset())
        seasonal_allergies = queryset.filter(seasonal='y')
        serializer = self.get_serializer(seasonal_allergies, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def medications(self, request, pk=None):
        """Get all medications for a specific allergy."""
        allergy = self.get_object()
        medications = allergy.medications.all()
        from apps.Medication.serializers import MedicationListSerializer
        serializer = MedicationListSerializer(medications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_medication(self, request, pk=None):
        """Add a medication to an allergy."""
        allergy = self.get_object()
        medication_id = request.data.get('medication_id')
        
        if not medication_id:
            return Response(
                {'error': 'medication_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from apps.Medication.models.medication import Medication
            medication = Medication.objects.get(id=medication_id)
            allergy.medications.add(medication)
            return Response({'message': 'Medication added successfully'})
        except Medication.DoesNotExist:
            return Response(
                {'error': 'Medication not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def remove_medication(self, request, pk=None):
        """Remove a medication from an allergy."""
        allergy = self.get_object()
        medication_id = request.data.get('medication_id')
        
        if not medication_id:
            return Response(
                {'error': 'medication_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from apps.Medication.models.medication import Medication
            medication = Medication.objects.get(id=medication_id)
            allergy.medications.remove(medication)
            return Response({'message': 'Medication removed successfully'})
        except Medication.DoesNotExist:
            return Response(
                {'error': 'Medication not found'},
                status=status.HTTP_404_NOT_FOUND
            )
