from rest_framework import serializers
from apps.Medication.models.medication import Medication
from apps.Patient.models.patient import Patient


class MedicationSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for Medication model.
    Includes patient information and usage schedule.
    """
    patient_name = serializers.SerializerMethodField()
    usage_schedule = serializers.SerializerMethodField()
    
    class Meta:
        model = Medication
        fields = [
            'id',
            'patient',
            'patient_name',
            'medication_name',
            'medication_type',
            'medication_costs',
            'when_to_use',
            'usage_schedule'
        ]
        read_only_fields = ['id']
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_usage_schedule(self, obj):
        """Returns a human-readable usage schedule."""
        if obj.when_to_use:
            schedule_map = {'m': 'morning', 'n': 'night'}
            return [schedule_map.get(time, time) for time in obj.when_to_use]
        return []


class MedicationCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Medication records.
    """
    patient_id = serializers.IntegerField(required=False)
    
    class Meta:
        model = Medication
        fields = [
            'patient_id',
            'medication_name',
            'medication_type',
            'medication_costs',
            'when_to_use'
        ]
    
    def validate_patient_id(self, value):
        """Validates that the patient exists."""
        if not Patient.objects.filter(id=value).exists():
            raise serializers.ValidationError("Patient with this ID does not exist.")
        return value
    
    def create(self, validated_data):
        """Creates a new medication record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            validated_data['patient'] = Patient.objects.get(id=patient_id)
        
        medication = Medication.objects.create(**validated_data)
        return medication
    
    def update(self, instance, validated_data):
        """Updates an existing medication record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            instance.patient = Patient.objects.get(id=patient_id)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class MedicationListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing medications.
    Used in list views and nested serializers.
    """
    patient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Medication
        fields = [
            'id',
            'patient_name',
            'medication_name',
            'medication_type',
            'medication_costs'
        ]
    
    def get_patient_name(self, obj):
        """Returns the patient's name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
