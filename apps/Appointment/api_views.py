from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from datetime import date, timedelta
from apps.core.api_viewsets import PatientFilteredViewSet
from apps.Appointment.models.appointment import Appointment
from apps.Appointment.serializers import (
    AppointmentSerializer,
    AppointmentCreateUpdateSerializer,
    AppointmentListSerializer
)


class AppointmentViewSet(PatientFilteredViewSet):
    """
    API ViewSet for Appointment model.
    
    Endpoints:
    - GET /api/appointments/ - List all appointments
    - POST /api/appointments/ - Create a new appointment
    - GET /api/appointments/{id}/ - Retrieve an appointment
    - PUT /api/appointments/{id}/ - Update an appointment
    - PATCH /api/appointments/{id}/ - Partially update an appointment
    - DELETE /api/appointments/{id}/ - Delete an appointment
    
    Custom actions:
    - GET /api/appointments/upcoming/ - Get upcoming appointments
    - GET /api/appointments/past/ - Get past appointments
    - GET /api/appointments/today/ - Get today's appointments
    - GET /api/appointments/statistics/ - Get appointment statistics
    
    Query parameters:
    - patient_id: Filter by patient ID
    - doctor: Filter by doctor name
    - status: Filter by status (upcoming/past/today)
    - start_date: Filter appointments from this date
    - end_date: Filter appointments until this date
    - search: Search in doctor name and address
    """
    queryset = Appointment.objects.select_related('patient', 'patient__user').all()
    search_fields = ['doctor', 'appointment_adress', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['appointment_date', 'appointment_time', 'doctor']
    ordering = ['-appointment_date', '-appointment_time']
    
    serializer_classes = {
        'list': AppointmentListSerializer,
        'create': AppointmentCreateUpdateSerializer,
        'update': AppointmentCreateUpdateSerializer,
        'partial_update': AppointmentCreateUpdateSerializer,
        'retrieve': AppointmentSerializer,
    }
    serializer_class = AppointmentSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by doctor
        doctor = self.request.query_params.get('doctor')
        if doctor:
            queryset = queryset.filter(doctor__icontains=doctor)
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status == 'upcoming':
            queryset = queryset.filter(appointment_date__gt=date.today())
        elif status == 'past':
            queryset = queryset.filter(appointment_date__lt=date.today())
        elif status == 'today':
            queryset = queryset.filter(appointment_date=date.today())
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(appointment_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(appointment_date__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming appointments (future dates)."""
        queryset = self.filter_queryset(self.get_queryset())
        upcoming = queryset.filter(appointment_date__gte=date.today()).order_by('appointment_date', 'appointment_time')
        serializer = self.get_serializer(upcoming, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def past(self, request):
        """Get past appointments."""
        queryset = self.filter_queryset(self.get_queryset())
        past = queryset.filter(appointment_date__lt=date.today()).order_by('-appointment_date', '-appointment_time')
        serializer = self.get_serializer(past, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's appointments."""
        queryset = self.filter_queryset(self.get_queryset())
        today_appointments = queryset.filter(appointment_date=date.today()).order_by('appointment_time')
        serializer = self.get_serializer(today_appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def this_week(self, request):
        """Get appointments for this week."""
        queryset = self.filter_queryset(self.get_queryset())
        start_week = date.today()
        end_week = start_week + timedelta(days=7)
        week_appointments = queryset.filter(
            appointment_date__gte=start_week,
            appointment_date__lte=end_week
        ).order_by('appointment_date', 'appointment_time')
        serializer = self.get_serializer(week_appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get appointment statistics.
        
        Returns aggregated data about appointments including:
        - Total appointments
        - Upcoming vs past appointments
        - Most visited doctors
        - Appointment patterns
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get doctor visit counts
        doctor_stats = queryset.values('doctor').annotate(
            visit_count=Count('id'),
            unique_patients=Count('patient', distinct=True)
        ).order_by('-visit_count')[:10]
        
        # Monthly appointment distribution
        from django.db.models import Count
        from django.db.models.functions import TruncMonth
        monthly_stats = queryset.annotate(
            month=TruncMonth('appointment_date')
        ).values('month').annotate(
            count=Count('id')
        ).order_by('month')
        
        # Overall statistics
        total_stats = {
            'total_appointments': queryset.count(),
            'upcoming_appointments': queryset.filter(appointment_date__gte=date.today()).count(),
            'past_appointments': queryset.filter(appointment_date__lt=date.today()).count(),
            'today_appointments': queryset.filter(appointment_date=date.today()).count(),
            'unique_doctors': queryset.values('doctor').distinct().count(),
            'patients_with_appointments': queryset.values('patient').distinct().count(),
            'appointments_with_accompany': queryset.exclude(accompany__isnull=True).exclude(accompany='').count(),
            'top_doctors': list(doctor_stats),
            'monthly_distribution': list(monthly_stats)
        }
        
        return Response(total_stats)
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """
        Get appointments in calendar format.
        
        Query parameters:
        - month: Month number (1-12)
        - year: Year (YYYY)
        """
        month = request.query_params.get('month', date.today().month)
        year = request.query_params.get('year', date.today().year)
        
        try:
            month = int(month)
            year = int(year)
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid month or year'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get appointments for the specified month
        queryset = self.filter_queryset(self.get_queryset())
        appointments = queryset.filter(
            appointment_date__year=year,
            appointment_date__month=month
        ).order_by('appointment_date', 'appointment_time')
        
        # Group by date
        calendar_data = {}
        for appointment in appointments:
            date_str = str(appointment.appointment_date)
            if date_str not in calendar_data:
                calendar_data[date_str] = []
            
            calendar_data[date_str].append({
                'id': appointment.id,
                'time': str(appointment.appointment_time) if appointment.appointment_time else None,
                'doctor': appointment.doctor,
                'patient': appointment.patient.user.username if appointment.patient and appointment.patient.user else 'Unknown',
                'address': appointment.appointment_adress
            })
        
        return Response({
            'month': month,
            'year': year,
            'appointments': calendar_data
        })
