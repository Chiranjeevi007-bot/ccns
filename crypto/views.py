from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
import base64
import json

from crypto.models import (
    Contact, EncryptedFile, EncryptedMessage, FileShare, 
    Group, GroupMembership, AuditLog, KeyVersion
)
from crypto.serializers import (
    ContactSerializer, ContactCreateSerializer, EncryptedFileSerializer,
    EncryptedFileUploadSerializer, EncryptedMessageSerializer, 
    EncryptedMessageCreateSerializer, FileShareSerializer, 
    FileShareCreateSerializer, GroupSerializer, GroupCreateSerializer,
    GroupMembershipSerializer, AuditLogSerializer, KeyVersionSerializer,
    PublicKeyUpdateSerializer, KeyRevertSerializer, FileDownloadSerializer,
    MessageDecryptSerializer
)
from crypto.crypto_utils import CryptoUtils, AuditTrail, KeyManager

User = get_user_model()


class ContactListCreateView(generics.ListCreateAPIView):
    """List and create contacts"""
    
    serializer_class = ContactSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user, is_active=True)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ContactCreateSerializer
        return ContactSerializer
    
    def perform_create(self, serializer):
        contact = serializer.save(owner=self.request.user)
        
        # Create audit log
        AuditTrail.create_log_entry(
            user=self.request.user,
            action='contact_add',
            resource_type='contact',
            resource_id=contact.id,
            details={'contact_email': contact.contact_email},
            ip_address=self.get_client_ip(),
            user_agent=self.request.META.get('HTTP_USER_AGENT')
        )


class ContactDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete contact"""
    
    serializer_class = ContactSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user)
    
    def perform_update(self, serializer):
        contact = serializer.save()
        
        # Create audit log
        AuditTrail.create_log_entry(
            user=self.request.user,
            action='contact_update',
            resource_type='contact',
            resource_id=contact.id,
            details={'contact_email': contact.contact_email},
            ip_address=self.get_client_ip(),
            user_agent=self.request.META.get('HTTP_USER_AGENT')
        )


class FileUploadView(APIView):
    """Upload encrypted file"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = EncryptedFileUploadSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Decode encrypted file data
                    encrypted_data = base64.b64decode(serializer.validated_data['file_data'])
                    
                    # Create encrypted file record
                    encrypted_file = EncryptedFile.objects.create(
                        owner=request.user,
                        filename=serializer.validated_data['filename'],
                        original_size=serializer.validated_data['original_size'],
                        encrypted_size=len(encrypted_data),
                        file_hash=CryptoUtils.calculate_hash(encrypted_data),
                        encrypted_data=encrypted_data,
                        encryption_key_wrapped=serializer.validated_data['encryption_key_wrapped'],
                        iv=serializer.validated_data['iv'],
                        signature=serializer.validated_data['signature']
                    )
                    
                    # Create audit log
                    AuditTrail.create_log_entry(
                        user=request.user,
                        action='file_upload',
                        resource_type='file',
                        resource_id=encrypted_file.id,
                        details={'filename': encrypted_file.filename, 'size': encrypted_file.original_size},
                        ip_address=self.get_client_ip(),
                        user_agent=request.META.get('HTTP_USER_AGENT')
                    )
                    
                    return Response(
                        EncryptedFileSerializer(encrypted_file).data,
                        status=status.HTTP_201_CREATED
                    )
            except Exception as e:
                return Response(
                    {'error': f'File upload failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FileListView(generics.ListAPIView):
    """List user's encrypted files"""
    
    serializer_class = EncryptedFileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EncryptedFile.objects.filter(owner=self.request.user)


class FileDownloadView(APIView):
    """Download encrypted file"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = FileDownloadSerializer(data=request.data)
        if serializer.is_valid():
            try:
                file_id = serializer.validated_data['file_id']
                encrypted_file = get_object_or_404(EncryptedFile, id=file_id, owner=request.user)
                
                # Create audit log
                AuditTrail.create_log_entry(
                    user=request.user,
                    action='file_download',
                    resource_type='file',
                    resource_id=encrypted_file.id,
                    details={'filename': encrypted_file.filename},
                    ip_address=self.get_client_ip(),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
                
                # Return encrypted file data and metadata
                return Response({
                    'file_id': str(encrypted_file.id),
                    'filename': encrypted_file.filename,
                    'encrypted_data': base64.b64encode(encrypted_file.encrypted_data).decode('utf-8'),
                    'encryption_key_wrapped': encrypted_file.encryption_key_wrapped,
                    'iv': encrypted_file.iv,
                    'signature': encrypted_file.signature,
                    'original_size': encrypted_file.original_size
                })
            except Exception as e:
                return Response(
                    {'error': f'File download failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MessageSendView(APIView):
    """Send encrypted message"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = EncryptedMessageCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Check if recipient exists and has active key
                    recipient_email = serializer.validated_data['recipient_email']
                    try:
                        recipient = User.objects.get(email=recipient_email, is_key_active=True)
                    except User.DoesNotExist:
                        return Response(
                            {'error': 'Recipient not found or key inactive'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    
                    # Create encrypted message
                    message = EncryptedMessage.objects.create(
                        sender=request.user,
                        recipient=recipient,
                        recipient_email=recipient_email,
                        message_type=serializer.validated_data['message_type'],
                        encrypted_content=serializer.validated_data['encrypted_content'],
                        encryption_key_wrapped=serializer.validated_data['encryption_key_wrapped'],
                        iv=serializer.validated_data['iv'],
                        signature=serializer.validated_data['signature'],
                        expires_at=serializer.validated_data.get('expires_at')
                    )
                    
                    # Create audit log
                    AuditTrail.create_log_entry(
                        user=request.user,
                        action='message_send',
                        resource_type='message',
                        resource_id=message.id,
                        details={'recipient': recipient_email, 'type': message.message_type},
                        ip_address=self.get_client_ip(),
                        user_agent=request.META.get('HTTP_USER_AGENT')
                    )
                    
                    return Response(
                        EncryptedMessageSerializer(message).data,
                        status=status.HTTP_201_CREATED
                    )
            except Exception as e:
                return Response(
                    {'error': f'Message send failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MessageListView(generics.ListAPIView):
    """List user's messages"""
    
    serializer_class = EncryptedMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EncryptedMessage.objects.filter(recipient=self.request.user).order_by('-created_at')


class MessageDetailView(generics.RetrieveAPIView):
    """Retrieve message details"""
    
    serializer_class = EncryptedMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EncryptedMessage.objects.filter(recipient=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        message = self.get_object()
        
        # Mark as read if not already
        if not message.is_read:
            message.is_read = True
            message.read_at = timezone.now()
            message.save()
            
            # Create audit log
            AuditTrail.create_log_entry(
                user=request.user,
                action='message_read',
                resource_type='message',
                resource_id=message.id,
                details={'sender': message.sender.email},
                ip_address=self.get_client_ip(),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
        
        return Response(self.get_serializer(message).data)


class FileShareView(APIView):
    """Share encrypted file"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = FileShareCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    file_id = serializer.validated_data['file_id']
                    encrypted_file = get_object_or_404(EncryptedFile, id=file_id, owner=request.user)
                    
                    # Create file share
                    file_share = FileShare.objects.create(
                        file=encrypted_file,
                        shared_by=request.user,
                        shared_with_email=serializer.validated_data['shared_with_email'],
                        permission=serializer.validated_data['permission'],
                        encryption_key_wrapped=serializer.validated_data['encryption_key_wrapped'],
                        expires_at=serializer.validated_data.get('expires_at')
                    )
                    
                    # Create audit log
                    AuditTrail.create_log_entry(
                        user=request.user,
                        action='file_share',
                        resource_type='file_share',
                        resource_id=file_share.id,
                        details={'filename': encrypted_file.filename, 'shared_with': file_share.shared_with_email},
                        ip_address=self.get_client_ip(),
                        user_agent=request.META.get('HTTP_USER_AGENT')
                    )
                    
                    return Response(
                        FileShareSerializer(file_share).data,
                        status=status.HTTP_201_CREATED
                    )
            except Exception as e:
                return Response(
                    {'error': f'File share failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FileShareListView(generics.ListAPIView):
    """List file shares"""
    
    serializer_class = FileShareSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return FileShare.objects.filter(shared_by=self.request.user, is_active=True)


class GroupListCreateView(generics.ListCreateAPIView):
    """List and create groups"""
    
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Group.objects.filter(members=self.request.user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return GroupCreateSerializer
        return GroupSerializer
    
    def perform_create(self, serializer):
        group = serializer.save(owner=self.request.user)
        
        # Add owner as member
        GroupMembership.objects.create(
            group=group,
            user=self.request.user,
            role='owner'
        )
        
        # Create audit log
        AuditTrail.create_log_entry(
            user=self.request.user,
            action='group_create',
            resource_type='group',
            resource_id=group.id,
            details={'group_name': group.name},
            ip_address=self.get_client_ip(),
            user_agent=self.request.META.get('HTTP_USER_AGENT')
        )


class GroupDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete group"""
    
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Group.objects.filter(members=self.request.user)


class GroupMembershipView(generics.ListCreateAPIView):
    """List and manage group memberships"""
    
    serializer_class = GroupMembershipSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        group_id = self.kwargs['group_id']
        return GroupMembership.objects.filter(group_id=group_id, group__members=self.request.user)


class PublicKeyUpdateView(APIView):
    """Update user's public key"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = PublicKeyUpdateSerializer(data=request.data)
        if serializer.is_valid():
            if not serializer.validated_data['confirm_update']:
                return Response(
                    {'error': 'Key update not confirmed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            try:
                new_public_key = serializer.validated_data['new_public_key']
                new_version = KeyManager.update_user_public_key(request.user, new_public_key)
                
                # Create audit log
                AuditTrail.create_log_entry(
                    user=request.user,
                    action='key_update',
                    resource_type='key',
                    resource_id=request.user.id,
                    details={'new_version': new_version},
                    ip_address=self.get_client_ip(),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
                
                return Response({
                    'message': 'Public key updated successfully',
                    'new_version': new_version,
                    'warning': 'Messages sent with old keys will fail until recipients update their contact mappings'
                })
            except Exception as e:
                return Response(
                    {'error': f'Key update failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PublicKeyRevertView(APIView):
    """Revert user's public key to previous version"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = KeyRevertSerializer(data=request.data)
        if serializer.is_valid():
            if not serializer.validated_data['confirm_revert']:
                return Response(
                    {'error': 'Key revert not confirmed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            try:
                previous_version = KeyManager.revert_user_public_key(request.user)
                
                # Create audit log
                AuditTrail.create_log_entry(
                    user=request.user,
                    action='key_update',
                    resource_type='key',
                    resource_id=request.user.id,
                    details={'reverted_to_version': previous_version},
                    ip_address=self.get_client_ip(),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
                
                return Response({
                    'message': 'Public key reverted successfully',
                    'current_version': previous_version
                })
            except Exception as e:
                return Response(
                    {'error': f'Key revert failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AuditLogListView(generics.ListAPIView):
    """List user's audit logs"""
    
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AuditLog.objects.filter(user=self.request.user).order_by('-timestamp')


class KeyVersionListView(generics.ListAPIView):
    """List user's key versions"""
    
    serializer_class = KeyVersionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return KeyVersion.objects.filter(user=self.request.user).order_by('-version')


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def verify_audit_trail(request):
    """Verify integrity of user's audit trail"""
    is_valid, message = AuditTrail.verify_chain(request.user)
    
    return Response({
        'is_valid': is_valid,
        'message': message
    })


def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip