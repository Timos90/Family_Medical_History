"""
Base ViewSet classes for common API functionality.
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated


class BaseModelViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet providing common functionality for all API endpoints.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    
    def get_serializer_class(self):
        """
        Returns appropriate serializer based on action.
        Override this method in child classes.
        """
        if hasattr(self, 'serializer_classes'):
            return self.serializer_classes.get(self.action, self.serializer_class)
        return super().get_serializer_class()
    
    @action(detail=False, methods=['get'])
    def count(self, request):
        """Returns the total count of objects."""
        count = self.filter_queryset(self.get_queryset()).count()
        return Response({'count': count})
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Returns recently created objects (last 5)."""
        queryset = self.filter_queryset(self.get_queryset())
        # Assuming models have id field for ordering
        recent = queryset.order_by('-id')[:5]
        serializer = self.get_serializer(recent, many=True)
        return Response(serializer.data)


class PatientFilteredViewSet(BaseModelViewSet):
    """
    ViewSet that filters results by patient.
    """
    
    def get_queryset(self):
        """
        Optionally filters queryset by patient_id query parameter.
        """
        queryset = super().get_queryset()
        patient_id = self.request.query_params.get('patient_id')
        
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filter by current user's patient profile if requested
        my_records = self.request.query_params.get('my_records')
        if my_records and my_records.lower() == 'true':
            if hasattr(self.request.user, 'patient'):
                queryset = queryset.filter(patient=self.request.user.patient)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """
        Returns records grouped by patient.
        """
        from django.db.models import Count
        queryset = self.filter_queryset(self.get_queryset())
        
        # Group by patient and count
        patient_stats = queryset.values('patient__id', 'patient__user__username').annotate(
            record_count=Count('id')
        ).order_by('-record_count')
        
        return Response(patient_stats)
