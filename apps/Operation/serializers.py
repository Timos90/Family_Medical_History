from rest_framework import serializers
from apps.Operation.models.operation import Operation
from apps.Patient.models.patient import Patient


class OperationSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for Operation model.
    """
    patient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Operation
        fields = [
            'id',
            'patient',
            'patient_name',
            'operation',
            'doctor_or_hospital',
            'operation_place',
            'operation_date',
            'operation_costs'
        ]
        read_only_fields = ['id']
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"


class OperationCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Operation records.
    """
    patient_id = serializers.IntegerField(required=False)
    
    class Meta:
        model = Operation
        fields = [
            'patient_id',
            'operation',
            'doctor_or_hospital',
            'operation_place',
            'operation_date',
            'operation_costs'
        ]
    
    def validate_patient_id(self, value):
        """Validates that the patient exists."""
        if not Patient.objects.filter(id=value).exists():
            raise serializers.ValidationError("Patient with this ID does not exist.")
        return value
    
    def create(self, validated_data):
        """Creates a new operation record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            validated_data['patient'] = Patient.objects.get(id=patient_id)
        
        operation = Operation.objects.create(**validated_data)
        return operation
    
    def update(self, instance, validated_data):
        """Updates an existing operation record."""
        patient_id = validated_data.pop('patient_id', None)
        
        if patient_id:
            instance.patient = Patient.objects.get(id=patient_id)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class OperationListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing operations.
    """
    patient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Operation
        fields = [
            'id',
            'patient',
            'patient_name',
            'operation',
            'operation_date',
            'operation_costs'
        ]
    
    def get_patient_name(self, obj):
        """Returns the patient's full name."""
        if obj.patient and obj.patient.user:
            return f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip()
        return "Unknown Patient"
