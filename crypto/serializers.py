from rest_framework import serializers
from django.contrib.auth import get_user_model
from crypto.models import (
    Contact, EncryptedFile, EncryptedMessage, FileShare, 
    Group, GroupMembership, AuditLog, KeyVersion
)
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


class ContactSerializer(serializers.ModelSerializer):
    """Contact serializer"""
    
    class Meta:
        model = Contact
        fields = ['id', 'contact_email', 'public_key', 'public_key_version', 
                 'is_active', 'is_verified', 'nickname', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ContactCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating contacts"""
    
    class Meta:
        model = Contact
        fields = ['contact_email', 'public_key', 'nickname']


class EncryptedFileSerializer(serializers.ModelSerializer):
    """Encrypted file serializer"""
    
    class Meta:
        model = EncryptedFile
        fields = ['id', 'filename', 'original_size', 'encrypted_size', 
                 'file_hash', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class EncryptedFileUploadSerializer(serializers.Serializer):
    """Serializer for file upload"""
    filename = serializers.CharField(max_length=255)
    file_data = serializers.CharField()  # Base64 encoded encrypted file
    encryption_key_wrapped = serializers.CharField()
    iv = serializers.CharField()
    signature = serializers.CharField()
    original_size = serializers.IntegerField()


class EncryptedMessageSerializer(serializers.ModelSerializer):
    """Encrypted message serializer"""
    
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    is_accessible = serializers.SerializerMethodField()
    time_remaining = serializers.SerializerMethodField()
    
    class Meta:
        model = EncryptedMessage
        fields = ['id', 'sender', 'sender_name', 'recipient_email', 'message_type', 
                 'is_read', 'read_at', 'is_destroyed', 'destroyed_at', 'expires_at', 
                 'is_accessible', 'time_remaining', 'created_at', 'updated_at']
        read_only_fields = ['id', 'sender', 'created_at', 'updated_at']
    
    def get_is_accessible(self, obj):
        return obj.is_accessible()
    
    def get_time_remaining(self, obj):
        """Get time remaining in minutes before expiration"""
        from django.utils import timezone
        if obj.expires_at:
            remaining = obj.expires_at - timezone.now()
            return max(0, int(remaining.total_seconds() / 60))
        return None


class EncryptedMessageCreateSerializer(serializers.Serializer):
    """Serializer for creating messages"""
    recipient_email = serializers.EmailField()
    message_type = serializers.ChoiceField(choices=EncryptedMessage.MESSAGE_TYPES)
    encrypted_content = serializers.CharField()
    encryption_key_wrapped = serializers.CharField()
    iv = serializers.CharField()
    signature = serializers.CharField()
    expires_at = serializers.DateTimeField(required=False)


class FileShareSerializer(serializers.ModelSerializer):
    """File share serializer"""
    
    file_name = serializers.CharField(source='file.filename', read_only=True)
    shared_by_name = serializers.CharField(source='shared_by.get_full_name', read_only=True)
    
    class Meta:
        model = FileShare
        fields = ['id', 'file', 'file_name', 'shared_by', 'shared_by_name', 
                 'shared_with_email', 'permission', 'is_active', 'expires_at', 
                 'access_count', 'last_accessed', 'created_at', 'updated_at']
        read_only_fields = ['id', 'shared_by', 'created_at', 'updated_at']


class FileShareCreateSerializer(serializers.Serializer):
    """Serializer for creating file shares"""
    file_id = serializers.UUIDField()
    shared_with_email = serializers.EmailField()
    permission = serializers.ChoiceField(choices=FileShare.PERMISSION_TYPES)
    encryption_key_wrapped = serializers.CharField()
    expires_at = serializers.DateTimeField(required=False)


class GroupSerializer(serializers.ModelSerializer):
    """Group serializer"""
    
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    member_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Group
        fields = ['id', 'name', 'description', 'owner', 'owner_name', 
                 'is_public', 'member_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']
    
    def get_member_count(self, obj):
        return obj.members.count()


class GroupMembershipSerializer(serializers.ModelSerializer):
    """Group membership serializer"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = GroupMembership
        fields = ['id', 'user', 'user_name', 'user_email', 'role', 
                 'joined_at', 'invited_by']
        read_only_fields = ['id', 'joined_at']


class GroupCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating groups"""
    
    class Meta:
        model = Group
        fields = ['name', 'description', 'is_public']


class AuditLogSerializer(serializers.ModelSerializer):
    """Audit log serializer"""
    
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'user_email', 'action', 'resource_type', 
                 'resource_id', 'details', 'ip_address', 'user_agent', 
                 'previous_hash', 'current_hash', 'timestamp']
        read_only_fields = ['id', 'user', 'timestamp']


class KeyVersionSerializer(serializers.ModelSerializer):
    """Key version serializer"""
    
    class Meta:
        model = KeyVersion
        fields = ['id', 'public_key', 'ed25519_public_key', 'key_id', 'version', 'is_active', 'created_at', 'revoked_at']
        read_only_fields = ['id', 'created_at', 'revoked_at']
        # Note: encrypted_private_key is intentionally excluded from serialization for security


class PublicKeyUpdateSerializer(serializers.Serializer):
    """Serializer for updating public key"""
    new_public_key = serializers.CharField()
    confirm_update = serializers.BooleanField()


class KeyRevertSerializer(serializers.Serializer):
    """Serializer for reverting public key"""
    confirm_revert = serializers.BooleanField()


class FileDownloadSerializer(serializers.Serializer):
    """Serializer for file download requests"""
    file_id = serializers.UUIDField()
    decryption_key = serializers.CharField()  # RSA-wrapped AES key


class MessageDecryptSerializer(serializers.Serializer):
    """Serializer for message decryption requests"""
    message_id = serializers.UUIDField()
    decryption_key = serializers.CharField()  # RSA-wrapped AES key
