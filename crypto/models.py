from django.db import models
from django.contrib.auth import get_user_model
import uuid
import json

User = get_user_model()


class Contact(models.Model):
    """User contacts for key management"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contacts')
    contact_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contacted_by', null=True, blank=True)
    contact_email = models.EmailField()  # Store email for non-registered contacts
    public_key = models.TextField()
    public_key_version = models.IntegerField(default=1)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    nickname = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'contacts'
        unique_together = ['owner', 'contact_email']
        verbose_name = 'Contact'
        verbose_name_plural = 'Contacts'
    
    def __str__(self):
        return f"{self.owner.email} -> {self.contact_email}"


class EncryptedFile(models.Model):
    """Encrypted file storage"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='encrypted_files')
    filename = models.CharField(max_length=255)
    original_size = models.BigIntegerField()
    encrypted_size = models.BigIntegerField()
    file_hash = models.CharField(max_length=64)  # SHA-256 hash
    encrypted_data = models.BinaryField()
    encryption_key_wrapped = models.TextField()  # RSA-wrapped AES key
    iv = models.CharField(max_length=32)  # Base64 encoded IV
    signature = models.TextField()  # Ed25519 signature
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'encrypted_files'
        verbose_name = 'Encrypted File'
        verbose_name_plural = 'Encrypted Files'
    
    def __str__(self):
        return f"{self.filename} ({self.owner.email})"


class EncryptedMessage(models.Model):
    """Encrypted message storage"""
    
    MESSAGE_TYPES = [
        ('text', 'Text Message'),
        ('file', 'File Message'),
        ('system', 'System Message'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    recipient_email = models.EmailField()  # For non-registered recipients
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    encrypted_content = models.TextField()
    encryption_key_wrapped = models.TextField()  # RSA-wrapped AES key
    iv = models.CharField(max_length=32)  # Base64 encoded IV
    signature = models.TextField()  # Ed25519 signature
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    is_destroyed = models.BooleanField(default=False)  # One-time read flag
    destroyed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)  # Auto-set to 1.5 hours from creation
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # File reference if message contains file
    file_reference = models.ForeignKey(EncryptedFile, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        db_table = 'encrypted_messages'
        verbose_name = 'Encrypted Message'
        verbose_name_plural = 'Encrypted Messages'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.sender.email} -> {self.recipient_email} ({self.message_type})"
    
    def is_accessible(self):
        """Check if message is still accessible (not destroyed and not expired)"""
        from django.utils import timezone
        
        # Check if already destroyed
        if self.is_destroyed:
            return False
        
        # Check if expired (1.5 hours = 90 minutes)
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        
        return True
    
    def mark_as_destroyed(self):
        """Mark message as destroyed after first read"""
        from django.utils import timezone
        self.is_destroyed = True
        self.destroyed_at = timezone.now()
        self.save()


class FileShare(models.Model):
    """File sharing permissions and access control"""
    
    PERMISSION_TYPES = [
        ('view', 'View Only'),
        ('download', 'Download'),
        ('share', 'Share'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey(EncryptedFile, on_delete=models.CASCADE, related_name='shares')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_files')
    shared_with = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_shares', null=True, blank=True)
    shared_with_email = models.EmailField()  # For non-registered users
    permission = models.CharField(max_length=10, choices=PERMISSION_TYPES, default='view')
    encryption_key_wrapped = models.TextField()  # RSA-wrapped AES key for recipient
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    access_count = models.IntegerField(default=0)
    last_accessed = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'file_shares'
        unique_together = ['file', 'shared_with_email']
        verbose_name = 'File Share'
        verbose_name_plural = 'File Shares'
    
    def __str__(self):
        return f"{self.file.filename} shared with {self.shared_with_email}"


class Group(models.Model):
    """Groups for sharing files and messages"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_groups')
    members = models.ManyToManyField(User, through='GroupMembership', through_fields=('group', 'user'), related_name='crypto_groups')
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'groups'
        verbose_name = 'Group'
        verbose_name_plural = 'Groups'
    
    def __str__(self):
        return self.name


class GroupMembership(models.Model):
    """Group membership with roles"""
    
    ROLES = [
        ('member', 'Member'),
        ('admin', 'Admin'),
        ('owner', 'Owner'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    invited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invited_memberships')
    
    class Meta:
        db_table = 'group_memberships'
        unique_together = ['group', 'user']
        verbose_name = 'Group Membership'
        verbose_name_plural = 'Group Memberships'
    
    def __str__(self):
        return f"{self.user.email} in {self.group.name} ({self.role})"


class AuditLog(models.Model):
    """Tamper-evident audit trail with hash chaining"""
    
    ACTION_TYPES = [
        ('login', 'User Login'),
        ('logout', 'User Logout'),
        ('file_upload', 'File Upload'),
        ('file_download', 'File Download'),
        ('file_share', 'File Share'),
        ('file_revoke', 'File Revoke'),
        ('message_send', 'Message Send'),
        ('message_read', 'Message Read'),
        ('key_generate', 'Key Generate'),
        ('key_update', 'Key Update'),
        ('contact_add', 'Contact Add'),
        ('contact_update', 'Contact Update'),
        ('group_create', 'Group Create'),
        ('group_join', 'Group Join'),
        ('group_leave', 'Group Leave'),
        ('access_denied', 'Access Denied'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    resource_type = models.CharField(max_length=50, blank=True, null=True)  # file, message, contact, etc.
    resource_id = models.UUIDField(null=True, blank=True)
    details = models.JSONField(default=dict)
    # Make ip_address optional because some audit events may not have a remote IP
    # (for example, background tasks or system-generated events).
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    previous_hash = models.CharField(max_length=64, blank=True, null=True)  # Previous log entry hash
    current_hash = models.CharField(max_length=64)  # Current log entry hash
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'action']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['current_hash']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.action} at {self.timestamp}"


class KeyVersion(models.Model):
    """Track key version history for compatibility management"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='key_versions')
    public_key = models.TextField()
    encrypted_private_key = models.TextField(null=True, blank=True)  # Encrypted with user password
    ed25519_public_key = models.TextField(null=True, blank=True)  # Ed25519 signing key
    key_id = models.CharField(max_length=64, null=True, blank=True)  # Short identifier
    version = models.IntegerField()
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'key_versions'
        unique_together = ['user', 'version']
        verbose_name = 'Key Version'
        verbose_name_plural = 'Key Versions'
        ordering = ['-version']
    
    def __str__(self):
        return f"{self.user.email} - Key v{self.version}"