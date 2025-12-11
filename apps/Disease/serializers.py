from rest_framework import serializers
from apps.Disease.models.disease import Disease
from apps.Patient.models.patient import Patient
from apps.Medication.models.medication import Medication


class DiseaseSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for Disease model.
    Includes patient information and related medications.
    """
    patient_name = serializers.SerializerMethodField()
    medications_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Disease
        fields = [
            'id',
            'patient',
            'patient_name',
            'disease',
            'hereditary',
            'disease_start_date',
            'medications',
            'medications_info'
        ]
        read_only_fields = ['id']
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_medications_info(self, obj):
        """Returns information about related medications."""
        return [{
            'id': med.id,
            'name': med.medication_name,
            'type': med.medication_type,
            'costs': med.medication_costs
        } for med in obj.medications.all()]


class DiseaseCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Disease records.
    Allows linking to patient and medications.
    """
    patient_id = serializers.IntegerField(required=False)
    medication_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True
    )
    
    class Meta:
        model = Disease
        fields = [
            'patient_id',
            'disease',
            'hereditary',
            'disease_start_date',
            'medication_ids'
        ]
    
    def validate_patient_id(self, value):
        """Validates that the patient exists."""
        if not Patient.objects.filter(id=value).exists():
            raise serializers.ValidationError("Patient with this ID does not exist.")
        return value
    
    def validate_medication_ids(self, value):
        """Validates that all medication IDs exist."""
        if value:
            existing_ids = set(Medication.objects.filter(id__in=value).values_list('id', flat=True))
            invalid_ids = set(value) - existing_ids
            if invalid_ids:
                raise serializers.ValidationError(f"Medications with IDs {invalid_ids} do not exist.")
        return value
    
    def create(self, validated_data):
        """Creates a new disease record with medications."""
        medication_ids = validated_data.pop('medication_ids', [])
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            validated_data['patient'] = Patient.objects.get(id=patient_id)
        
        disease = Disease.objects.create(**validated_data)
        
        # Add medications if provided
        if medication_ids:
            medications = Medication.objects.filter(id__in=medication_ids)
            disease.medications.set(medications)
        
        return disease
    
    def update(self, instance, validated_data):
        """Updates an existing disease record."""
        medication_ids = validated_data.pop('medication_ids', None)
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            instance.patient = Patient.objects.get(id=patient_id)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        # Update medications if provided
        if medication_ids is not None:
            medications = Medication.objects.filter(id__in=medication_ids)
            instance.medications.set(medications)
        
        return instance


class DiseaseListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing diseases.
    Used in list views for better performance.
    """
    patient_name = serializers.SerializerMethodField()
    medications_count = serializers.SerializerMethodField()
    is_hereditary = serializers.SerializerMethodField()
    
    class Meta:
        model = Disease
        fields = [
            'id',
            'patient',
            'patient_name',
            'disease',
            'is_hereditary',
            'disease_start_date',
            'medications_count'
        ]
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_medications_count(self, obj):
        """Returns the count of medications for this disease."""
        return obj.medications.count()
    
    def get_is_hereditary(self, obj):
        """Returns a boolean indicating if the disease is hereditary."""
        return obj.hereditary == 'y'


class DiseaseStatisticsSerializer(serializers.Serializer):
    """
    Serializer for disease statistics.
    Used for aggregated data and analytics.
    """
    disease_name = serializers.CharField()
    patient_count = serializers.IntegerField()
    hereditary_count = serializers.IntegerField()
    non_hereditary_count = serializers.IntegerField()
    average_medications = serializers.FloatField()
    earliest_onset = serializers.DateField(allow_null=True)
