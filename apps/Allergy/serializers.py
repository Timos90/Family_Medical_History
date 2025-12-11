from rest_framework import serializers
from apps.Allergy.models.allergy import Allergy
from apps.Patient.models.patient import Patient
from apps.Medication.models.medication import Medication


class AllergySerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for Allergy model.
    Includes patient information and related medications.
    """
    patient_name = serializers.SerializerMethodField()
    medications_info = serializers.SerializerMethodField()
    season_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Allergy
        fields = [
            'id',
            'patient',
            'patient_name',
            'allergy_type',
            'medications',
            'medications_info',
            'hereditary',
            'seasonal',
            'which_season',
            'season_display',
            'causes'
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
    
    def get_season_display(self, obj):
        """Returns the full season name."""
        if obj.which_season:
            season_map = {
                's': 'Summer',
                'w': 'Winter',
                'a': 'Autumn',
                'sp': 'Spring'
            }
            return season_map.get(obj.which_season, obj.which_season)
        return None


class AllergyCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Allergy records.
    """
    patient_id = serializers.IntegerField(required=False)
    medication_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True
    )
    
    class Meta:
        model = Allergy
        fields = [
            'patient_id',
            'allergy_type',
            'medication_ids',
            'hereditary',
            'seasonal',
            'which_season',
            'causes'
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
    
    def validate(self, attrs):
        """Custom validation for seasonal allergies."""
        if attrs.get('seasonal') == 'y' and not attrs.get('which_season'):
            raise serializers.ValidationError(
                "Season must be specified for seasonal allergies."
            )
        return attrs
    
    def create(self, validated_data):
        """Creates a new allergy record with medications."""
        medication_ids = validated_data.pop('medication_ids', [])
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            validated_data['patient'] = Patient.objects.get(id=patient_id)
        
        allergy = Allergy.objects.create(**validated_data)
        
        # Add medications if provided
        if medication_ids:
            medications = Medication.objects.filter(id__in=medication_ids)
            allergy.medications.set(medications)
        
        return allergy
    
    def update(self, instance, validated_data):
        """Updates an existing allergy record."""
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


class AllergyListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing allergies.
    """
    patient_name = serializers.SerializerMethodField()
    is_hereditary = serializers.SerializerMethodField()
    is_seasonal = serializers.SerializerMethodField()
    medications_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Allergy
        fields = [
            'id',
            'patient',
            'patient_name',
            'allergy_type',
            'is_hereditary',
            'is_seasonal',
            'which_season',
            'medications_count'
        ]
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
    
    def get_is_hereditary(self, obj):
        """Returns boolean for hereditary status."""
        return obj.hereditary == 'y'
    
    def get_is_seasonal(self, obj):
        """Returns boolean for seasonal status."""
        return obj.seasonal == 'y'
    
    def get_medications_count(self, obj):
        """Returns the count of medications for this allergy."""
        return obj.medications.count()
