from rest_framework import serializers
from django.contrib.auth import get_user_model
from users.models import UserProfile

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """User serializer for API responses"""
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'}, min_length=8)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'password', 'public_key', 'public_key_version', 'is_key_active', 'created_at']
        read_only_fields = ['id', 'created_at', 'public_key', 'public_key_version', 'is_key_active']
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def create(self, validated_data):
        """Create user with hashed password"""
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.username = user.email  # Set username to email
        user.set_password(password)  # Hash the password
        user.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile serializer"""
    
    class Meta:
        model = UserProfile
        fields = ['bio', 'avatar', 'phone_number', 'organization', 'timezone', 
                 'show_email', 'show_phone', 'allow_file_sharing', 'allow_message_receiving']
        read_only_fields = ['created_at', 'updated_at']
