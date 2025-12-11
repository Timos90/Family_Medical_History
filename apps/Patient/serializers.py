from rest_framework import serializers
from django.contrib.auth.models import User
from apps.Patient.models.patient import Patient
from apps.User.serializers import UserSerializer


class PatientSerializer(serializers.ModelSerializer):
    """
    Serializer for Patient model.
    Includes nested user information and all patient-specific fields.
    """
    user = UserSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id',
            'user',
            'full_name',
            'phone_number',
            'date_of_birth',
            'age',
            'current_city',
            'gender'
        ]
        read_only_fields = ['id']
    
    def get_full_name(self, obj):
        """Returns the full name of the patient from the associated user."""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip()
        return "Unassigned Patient"
    
    def get_age(self, obj):
        """Calculates and returns the patient's age based on date of birth."""
        if obj.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - obj.date_of_birth.year - (
                (today.month, today.day) < (obj.date_of_birth.month, obj.date_of_birth.day)
            )
        return None


class PatientCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating Patient records.
    Allows associating with existing user or creating new user.
    """
    user_id = serializers.IntegerField(required=False, allow_null=True)
    username = serializers.CharField(required=False, allow_null=True)
    
    class Meta:
        model = Patient
        fields = [
            'user_id',
            'username',
            'phone_number',
            'date_of_birth',
            'current_city',
            'gender'
        ]
    
    def validate(self, attrs):
        """Validates that either user_id or username is provided for user association."""
        user_id = attrs.get('user_id')
        username = attrs.get('username')
        
        if user_id:
            if not User.objects.filter(id=user_id).exists():
                raise serializers.ValidationError("User with this ID does not exist.")
        elif username:
            if not User.objects.filter(username=username).exists():
                raise serializers.ValidationError("User with this username does not exist.")
        
        return attrs
    
    def create(self, validated_data):
        """Creates a new patient record."""
        user_id = validated_data.pop('user_id', None)
        username = validated_data.pop('username', None)
        
        user = None
        if user_id:
            user = User.objects.get(id=user_id)
        elif username:
            user = User.objects.get(username=username)
        
        patient = Patient.objects.create(user=user, **validated_data)
        return patient
    
    def update(self, instance, validated_data):
        """Updates an existing patient record."""
        user_id = validated_data.pop('user_id', None)
        username = validated_data.pop('username', None)
        
        if user_id:
            instance.user = User.objects.get(id=user_id)
        elif username:
            instance.user = User.objects.get(username=username)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class PatientListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing patients.
    Used in list views for better performance.
    """
    user_full_name = serializers.SerializerMethodField()
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Patient
        fields = [
            'id',
            'user_username',
            'user_full_name',
            'phone_number',
            'current_city',
            'gender'
        ]
    
    def get_user_full_name(self, obj):
        """Returns the full name of the patient."""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip()
        return "Unassigned Patient"


class PatientDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for single patient view.
    Includes all related data counts and statistics.
    """
    user = UserSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    diseases_count = serializers.SerializerMethodField()
    medications_count = serializers.SerializerMethodField()
    allergies_count = serializers.SerializerMethodField()
    appointments_count = serializers.SerializerMethodField()
    operations_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id',
            'user',
            'full_name',
            'phone_number',
            'date_of_birth',
            'age',
            'current_city',
            'gender',
            'diseases_count',
            'medications_count',
            'allergies_count',
            'appointments_count',
            'operations_count'
        ]
    
    def get_full_name(self, obj):
        """Returns the full name of the patient."""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip()
        return "Unassigned Patient"
    
    def get_age(self, obj):
        """Calculates and returns the patient's age."""
        if obj.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - obj.date_of_birth.year - (
                (today.month, today.day) < (obj.date_of_birth.month, obj.date_of_birth.day)
            )
        return None
    
    def get_diseases_count(self, obj):
        """Returns the count of diseases for this patient."""
        return obj.disease_set.count()
    
    def get_medications_count(self, obj):
        """Returns the count of medications for this patient."""
        return obj.medication_set.count()
    
    def get_allergies_count(self, obj):
        """Returns the count of allergies for this patient."""
        return obj.allergy_set.count()
    
    def get_appointments_count(self, obj):
        """Returns the count of appointments for this patient."""
        return obj.appointment_set.count()
    
    def get_operations_count(self, obj):
        """Returns the count of operations for this patient."""
        return obj.operation_set.count()
