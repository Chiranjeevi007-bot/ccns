from rest_framework import serializers
from django.contrib.auth import get_user_model
from users.models import UserProfile

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """User serializer for API responses"""
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'public_key', 'public_key_version', 'is_key_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile serializer"""
    
    class Meta:
        model = UserProfile
        fields = ['bio', 'avatar', 'phone_number', 'organization', 'timezone', 
                 'show_email', 'show_phone', 'allow_file_sharing', 'allow_message_receiving']
        read_only_fields = ['created_at', 'updated_at']
