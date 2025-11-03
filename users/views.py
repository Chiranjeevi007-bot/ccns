from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db import transaction

from users.models import UserProfile
from users.serializers import UserSerializer, UserProfileSerializer
from crypto.crypto_utils import KeyManager, AuditTrail

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """User registration with automatic key generation"""
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Get password before hashing
                    raw_password = request.data.get('password')
                    
                    # Create user (password is hashed in serializer)
                    user = serializer.save()
                    
                    # Generate cryptographic keys with user's password for encryption
                    # SECURITY: Private keys are encrypted with password and stored server-side
                    # Only public keys are returned for email notification
                    key_info = KeyManager.generate_user_keys(user, raw_password)
                    
                    # Create user profile
                    UserProfile.objects.create(user=user)
                    
                    # Create authentication token
                    token, created = Token.objects.get_or_create(user=user)
                    
                    # Send public key to user's email
                    try:
                        send_mail(
                            'Welcome to CCNS - Your Public Key',
                            f'Welcome to CCNS!\n\nYour public key (Version {key_info["version"]}) has been generated:\n\n{key_info["rsa_public"]}\n\nKey ID: {key_info["key_id"]}\n\nPlease save this key securely. You can generate additional keys from the Key Manager.',
                            settings.EMAIL_HOST_USER,
                            [user.email],
                            fail_silently=False,
                        )
                    except Exception as e:
                        # Log email sending error but don't fail registration
                        print(f"Failed to send email: {e}")
                    
                    # Create audit log
                    AuditTrail.create_log_entry(
                        user=user,
                        action='key_generate',
                        resource_type='user',
                        resource_id=user.id,
                        details={'email': user.email, 'version': key_info['version']},
                        ip_address=get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT')
                    )
                    
                    return Response({
                        'user': UserSerializer(user).data,
                        'token': token.key,
                        'message': 'Registration successful. Public key sent to your email.'
                    }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response(
                    {'error': f'Registration failed: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(generics.GenericAPIView):
    """User login"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=email, password=password)
        
        if user:
            if not user.is_key_active:
                return Response(
                    {'error': 'Account key is inactive. Please contact support.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token, created = Token.objects.get_or_create(user=user)
            
            # Create audit log
            AuditTrail.create_log_entry(
                user=user,
                action='login',
                resource_type='user',
                resource_id=user.id,
                details={'email': user.email},
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key,
                'message': 'Login successful'
            })
        else:
            # Create audit log for failed login attempt
            try:
                user = User.objects.get(email=email)
                AuditTrail.create_log_entry(
                    user=user,
                    action='access_denied',
                    resource_type='user',
                    resource_id=user.id,
                    details={'reason': 'Invalid password', 'email': email},
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
            except User.DoesNotExist:
                pass
            
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )


class UserLogoutView(generics.GenericAPIView):
    """User logout"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            # Delete authentication token
            request.user.auth_token.delete()
            
            # Create audit log
            AuditTrail.create_log_entry(
                user=request.user,
                action='logout',
                resource_type='user',
                resource_id=request.user.id,
                details={'email': request.user.email},
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            return Response({'message': 'Logout successful'})
        except Exception as e:
            return Response(
                {'error': f'Logout failed: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile management"""
    
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class UserDetailView(generics.RetrieveAPIView):
    """Get current user details"""
    
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_user_public_key(request):
    """Get user's current public key"""
    return Response({
        'public_key': request.user.public_key,
        'version': request.user.public_key_version,
        'is_active': request.user.is_key_active
    })


def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip