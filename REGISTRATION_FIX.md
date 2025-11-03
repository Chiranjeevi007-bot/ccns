# Registration Bad Request Error - Fixed

## Problem
The registration endpoint `/api/auth/register/` was returning a **400 Bad Request** error when users tried to register.

## Root Causes

### 1. Missing Password Field in Serializer
The `UserSerializer` didn't include the `password` field, so when the frontend sent password data, it wasn't being validated or processed by the serializer.

### 2. Username Field Requirement
The User model had `REQUIRED_FIELDS = ['username']` which required a username during registration, but the frontend was only sending email, password, first_name, and last_name.

### 3. Improper Password Handling
The view was trying to set the password manually after serializer.save(), but the password wasn't being passed through the serializer properly.

## Solutions Applied

### 1. Updated UserSerializer (`users/serializers.py`)
```python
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
```

**Changes:**
- Added `password` field as write-only with min_length validation
- Implemented custom `create()` method to properly hash the password
- Set username to email automatically
- Made email, first_name, and last_name required fields

### 2. Updated User Model (`users/models.py`)
```python
# Override username to use email
USERNAME_FIELD = 'email'
REQUIRED_FIELDS = []  # No additional required fields since email is the USERNAME_FIELD
```

**Changes:**
- Removed 'username' from `REQUIRED_FIELDS` since we're using email as the username field

### 3. Simplified Registration View (`users/views.py`)
```python
def create(self, request, *args, **kwargs):
    serializer = self.get_serializer(data=request.data)
    if serializer.is_valid():
        try:
            with transaction.atomic():
                # Create user (password is hashed in serializer)
                user = serializer.save()
                # ... rest of the code
```

**Changes:**
- Removed redundant password setting and username assignment (now handled in serializer)
- Simplified the user creation process

## Testing

The registration endpoint now accepts the following JSON payload:
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "first_name": "John",
  "last_name": "Doe"
}
```

And returns a successful 201 response:
```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "public_key": "...",
    "public_key_version": 1,
    "is_key_active": true,
    "created_at": "2025-11-03T..."
  },
  "token": "auth_token_string",
  "message": "Registration successful. Public key sent to your email."
}
```

## Validation Rules

The registration now enforces:
- Email is required and must be unique
- Password is required and must be at least 8 characters
- First name is required
- Last name is required
- Password is automatically hashed using Django's secure password hashing

## Result

✅ Registration endpoint now works correctly
✅ Proper password validation and hashing
✅ All required fields are validated
✅ Username field is automatically set to email
✅ Better error messages for validation failures
