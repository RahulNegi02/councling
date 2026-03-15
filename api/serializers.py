from rest_framework import serializers
from django.contrib.auth.models import User
from .models import *

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = StudentProfile
        fields = '__all__'

class AdminProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = AdminProfile
        fields = '__all__'

class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = '__all__'

class AcademicMarksSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicMarks
        fields = '__all__'
        read_only_fields = ['hs_total', 'twelfth_total']

class SeatAllocationSerializer(serializers.ModelSerializer):
    preferred_branch1_name = serializers.CharField(source='preferred_branch1.name', read_only=True)
    preferred_branch2_name = serializers.CharField(source='preferred_branch2.name', read_only=True)
    allocated_branch_name = serializers.CharField(source='allocated_branch.name', read_only=True)
    
    class Meta:
        model = SeatAllocation
        fields = '__all__'

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'

class OfferLetterSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfferLetter
        fields = '__all__'

class StudentRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    phone = serializers.CharField()
    address = serializers.CharField()
    date_of_birth = serializers.DateField()
    gender = serializers.CharField()
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'phone', 'address', 'date_of_birth', 'gender']
    
    def create(self, validated_data):
        profile_data = {
            'phone': validated_data.pop('phone'),
            'address': validated_data.pop('address'),
            'date_of_birth': validated_data.pop('date_of_birth'),
            'gender': validated_data.pop('gender'),
        }
        
        user = User.objects.create_user(**validated_data)
        StudentProfile.objects.create(user=user, **profile_data)
        return user

class AdminRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    department = serializers.CharField()
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'department']
    
    def create(self, validated_data):
        department = validated_data.pop('department')
        user = User.objects.create_user(**validated_data)
        AdminProfile.objects.create(user=user, department=department)
        return user