from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q, Min, Max
from apps.core.api_viewsets import PatientFilteredViewSet
from apps.Operation.models.operation import Operation
from apps.Operation.serializers import (
    OperationSerializer,
    OperationCreateUpdateSerializer,
    OperationListSerializer
)


class OperationViewSet(PatientFilteredViewSet):
    """
    API ViewSet for Operation model.
    
    Endpoints:
    - GET /api/operations/ - List all operations
    - POST /api/operations/ - Create a new operation
    - GET /api/operations/{id}/ - Retrieve an operation
    - PUT /api/operations/{id}/ - Update an operation
    - PATCH /api/operations/{id}/ - Partially update an operation
    - DELETE /api/operations/{id}/ - Delete an operation
    
    Custom actions:
    - GET /api/operations/statistics/ - Get operation statistics
    - GET /api/operations/cost_analysis/ - Get cost analysis
    - GET /api/operations/by_hospital/ - Get operations grouped by hospital
    
    Query parameters:
    - patient_id: Filter by patient ID
    - operation: Filter by operation name
    - doctor_or_hospital: Filter by doctor or hospital
    - operation_place: Filter by operation place
    - start_date: Filter operations from this date
    - end_date: Filter operations until this date
    - min_cost: Filter by minimum cost
    - max_cost: Filter by maximum cost
    - search: Search in operation, doctor/hospital, and place
    """
    queryset = Operation.objects.select_related('patient', 'patient__user').all()
    search_fields = ['operation', 'doctor_or_hospital', 'operation_place', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['operation_date', 'operation_costs', 'operation']
    ordering = ['-operation_date']
    
    serializer_classes = {
        'list': OperationListSerializer,
        'create': OperationCreateUpdateSerializer,
        'update': OperationCreateUpdateSerializer,
        'partial_update': OperationCreateUpdateSerializer,
        'retrieve': OperationSerializer,
    }
    serializer_class = OperationSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by operation name
        operation = self.request.query_params.get('operation')
        if operation:
            queryset = queryset.filter(operation__icontains=operation)
        
        # Filter by doctor or hospital
        doctor_or_hospital = self.request.query_params.get('doctor_or_hospital')
        if doctor_or_hospital:
            queryset = queryset.filter(doctor_or_hospital__icontains=doctor_or_hospital)
        
        # Filter by operation place
        operation_place = self.request.query_params.get('operation_place')
        if operation_place:
            queryset = queryset.filter(operation_place__icontains=operation_place)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(operation_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(operation_date__lte=end_date)
        
        # Filter by cost range
        min_cost = self.request.query_params.get('min_cost')
        max_cost = self.request.query_params.get('max_cost')
        if min_cost:
            queryset = queryset.filter(operation_costs__gte=min_cost)
        if max_cost:
            queryset = queryset.filter(operation_costs__lte=max_cost)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get operation statistics.
        
        Returns aggregated data about operations including:
        - Total operations
        - Average cost
        - Most common operations
        - Top hospitals/doctors
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get operation type counts
        operation_stats = queryset.values('operation').annotate(
            count=Count('id'),
            avg_cost=Avg('operation_costs'),
            total_cost=Sum('operation_costs')
        ).order_by('-count')[:10]
        
        # Get hospital/doctor statistics
        hospital_stats = queryset.values('doctor_or_hospital').annotate(
            operation_count=Count('id'),
            total_cost=Sum('operation_costs'),
            avg_cost=Avg('operation_costs'),
            unique_patients=Count('patient', distinct=True)
        ).order_by('-operation_count')[:10]
        
        # Get place statistics
        place_stats = queryset.exclude(
            operation_place__isnull=True
        ).exclude(
            operation_place=''
        ).values('operation_place').annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        
        # Yearly distribution
        from django.db.models.functions import TruncYear
        yearly_stats = queryset.exclude(
            operation_date__isnull=True
        ).annotate(
            year=TruncYear('operation_date')
        ).values('year').annotate(
            count=Count('id'),
            total_cost=Sum('operation_costs')
        ).order_by('year')
        
        # Overall statistics
        total_stats = {
            'total_operations': queryset.count(),
            'total_cost': queryset.aggregate(total=Sum('operation_costs'))['total'] or 0,
            'average_cost': queryset.aggregate(avg=Avg('operation_costs'))['avg'] or 0,
            'patients_with_operations': queryset.values('patient').distinct().count(),
            'unique_operation_types': queryset.values('operation').distinct().count(),
            'unique_hospitals': queryset.values('doctor_or_hospital').distinct().count(),
            'top_operations': list(operation_stats),
            'top_hospitals': list(hospital_stats),
            'top_places': list(place_stats),
            'yearly_distribution': list(yearly_stats)
        }
        
        return Response(total_stats)
    
    @action(detail=False, methods=['get'])
    def cost_analysis(self, request):
        """
        Get detailed cost analysis for operations.
        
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
            total_cost=Sum('operation_costs'),
            operation_count=Count('id'),
            avg_cost_per_operation=Avg('operation_costs')
        ).order_by('-total_cost')[:10]
        
        # Cost by operation type
        operation_costs = queryset.values('operation').annotate(
            total_cost=Sum('operation_costs'),
            count=Count('id'),
            avg_cost=Avg('operation_costs'),
            min_cost=Min('operation_costs'),
            max_cost=Max('operation_costs')
        ).order_by('-total_cost')[:10]
        
        # Cost by hospital
        hospital_costs = queryset.values('doctor_or_hospital').annotate(
            total_cost=Sum('operation_costs'),
            operation_count=Count('id'),
            avg_cost=Avg('operation_costs')
        ).order_by('-total_cost')[:10]
        
        # Cost trends over time
        from django.db.models.functions import TruncMonth
        from django.db.models import Min, Max
        monthly_costs = queryset.exclude(
            operation_date__isnull=True
        ).annotate(
            month=TruncMonth('operation_date')
        ).values('month').annotate(
            total_cost=Sum('operation_costs'),
            operation_count=Count('id'),
            avg_cost=Avg('operation_costs')
        ).order_by('month')
        
        return Response({
            'summary': {
                'total_cost': queryset.aggregate(total=Sum('operation_costs'))['total'] or 0,
                'average_cost': queryset.aggregate(avg=Avg('operation_costs'))['avg'] or 0,
                'min_cost': queryset.aggregate(min=Min('operation_costs'))['min'] or 0,
                'max_cost': queryset.aggregate(max=Max('operation_costs'))['max'] or 0,
                'total_operations': queryset.count()
            },
            'top_patients_by_cost': list(patient_costs),
            'cost_by_operation_type': list(operation_costs),
            'cost_by_hospital': list(hospital_costs),
            'monthly_trend': list(monthly_costs)
        })
    
    @action(detail=False, methods=['get'])
    def by_hospital(self, request):
        """Get operations grouped by hospital/doctor."""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Group by hospital/doctor
        grouped = {}
        for operation in queryset:
            hospital = operation.doctor_or_hospital or 'Unspecified'
            if hospital not in grouped:
                grouped[hospital] = []
            grouped[hospital].append({
                'id': operation.id,
                'operation': operation.operation,
                'date': str(operation.operation_date) if operation.operation_date else None,
                'cost': str(operation.operation_costs),
                'patient_id': operation.patient.id if operation.patient else None,
                'patient_name': f"{operation.patient.user.first_name} {operation.patient.user.last_name}" if operation.patient and operation.patient.user else 'Unknown'
            })
        
        # Sort by number of operations
        sorted_grouped = dict(sorted(grouped.items(), key=lambda x: len(x[1]), reverse=True))
        
        return Response(sorted_grouped)
    
    @action(detail=False, methods=['get'])
    def timeline(self, request):
        """
        Get operations in timeline format.
        
        Returns operations ordered by date with patient information.
        """
        queryset = self.filter_queryset(self.get_queryset())
        operations = queryset.exclude(
            operation_date__isnull=True
        ).order_by('-operation_date')
        
        timeline_data = []
        for operation in operations:
            timeline_data.append({
                'id': operation.id,
                'date': str(operation.operation_date),
                'operation': operation.operation,
                'hospital': operation.doctor_or_hospital,
                'place': operation.operation_place,
                'cost': str(operation.operation_costs),
                'patient': {
                    'id': operation.patient.id if operation.patient else None,
                    'name': f"{operation.patient.user.first_name} {operation.patient.user.last_name}" if operation.patient and operation.patient.user else 'Unknown'
                }
            })
        
        return Response({
            'total': len(timeline_data),
            'timeline': timeline_data
        })
