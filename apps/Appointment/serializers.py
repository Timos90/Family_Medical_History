from rest_framework import serializers
from apps.Appointment.models.appointment import Appointment
from apps.Patient.models.patient import Patient


class AppointmentSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for Appointment model.
    """
    patient_name = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id',
            'patient',
            'patient_name',
            'doctor',
            'appointment_date',
            'appointment_time',
            'appointment_adress',
            'accompany',
            'status'
        ]
        read_only_fields = ['id']
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_status(self, obj):
        """Returns the appointment status based on date."""
        from datetime import date, datetime
        if obj.appointment_date:
            if obj.appointment_date < date.today():
                return "completed"
            elif obj.appointment_date == date.today():
                if obj.appointment_time:
                    now = datetime.now().time()
                    if obj.appointment_time < now:
                        return "completed"
                    else:
                        return "today"
                return "today"
            else:
                return "upcoming"
        return "unscheduled"


class AppointmentCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Appointment records.
    """
    patient_id = serializers.IntegerField(required=False)
    
    class Meta:
        model = Appointment
        fields = [
            'patient_id',
            'doctor',
            'appointment_date',
            'appointment_time',
            'appointment_adress',
            'accompany'
        ]
    
    def validate_patient_id(self, value):
        """Validates that the patient exists."""
        if not Patient.objects.filter(id=value).exists():
            raise serializers.ValidationError("Patient with this ID does not exist.")
        return value
    
    def validate(self, attrs):
        """Custom validation for appointments."""
        from datetime import date
        
        # Validate that appointment date is not in the past for new appointments
        if self.instance is None:  # Creating new appointment
            appointment_date = attrs.get('appointment_date')
            if appointment_date and appointment_date < date.today():
                raise serializers.ValidationError(
                    "Cannot create appointments in the past."
                )
        
        return attrs
    
    def create(self, validated_data):
        """Creates a new appointment record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            validated_data['patient'] = Patient.objects.get(id=patient_id)
        
        appointment = Appointment.objects.create(**validated_data)
        return appointment
    
    def update(self, instance, validated_data):
        """Updates an existing appointment record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            instance.patient = Patient.objects.get(id=patient_id)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class AppointmentListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing appointments.
    """
    patient_name = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id',
            'patient',
            'patient_name',
            'doctor',
            'appointment_date',
            'appointment_time',
            'status'
        ]
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_status(self, obj):
        """Returns the appointment status based on date."""
        from datetime import date, datetime
        if obj.appointment_date:
            if obj.appointment_date < date.today():
                return "completed"
            elif obj.appointment_date == date.today():
                return "today"
            else:
                return "upcoming"
        return "unscheduled"
