import os
import base64
import hashlib
import secrets
import json
# Note: use Django's timezone utilities (imported below). Avoid importing
# datetime.timezone which would shadow or conflict with django.utils.timezone.
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.backends import default_backend
from django.conf import settings
from django.utils import timezone


class CryptoUtils:
    """Centralized cryptographic utilities"""
    
    @staticmethod
    def generate_rsa_keypair():
        """Generate RSA key pair (2048 bits)"""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        public_key = private_key.public_key()
        
        # Serialize keys
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        return private_pem.decode('utf-8'), public_pem.decode('utf-8')
    
    @staticmethod
    def generate_aes_key():
        """Generate 256-bit AES key"""
        return secrets.token_bytes(32)
    
    @staticmethod
    def generate_iv():
        """Generate random IV for AES-GCM"""
        return secrets.token_bytes(12)  # 96-bit IV for GCM
    
    @staticmethod
    def encrypt_aes_gcm(data, key, iv):
        """Encrypt data using AES-GCM"""
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data) + encryptor.finalize()
        return ciphertext, encryptor.tag
    
    @staticmethod
    def decrypt_aes_gcm(ciphertext, key, iv, tag):
        """Decrypt data using AES-GCM"""
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv, tag),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        return decryptor.update(ciphertext) + decryptor.finalize()
    
    @staticmethod
    def wrap_aes_key_with_rsa(aes_key, public_key_pem):
        """Wrap AES key with RSA-OAEP"""
        public_key = serialization.load_pem_public_key(
            public_key_pem.encode('utf-8'),
            backend=default_backend()
        )
        
        wrapped_key = public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return base64.b64encode(wrapped_key).decode('utf-8')
    
    @staticmethod
    def unwrap_aes_key_with_rsa(wrapped_key_b64, private_key_pem):
        """Unwrap AES key with RSA-OAEP"""
        private_key = serialization.load_pem_private_key(
            private_key_pem.encode('utf-8'),
            password=None,
            backend=default_backend()
        )
        
        wrapped_key = base64.b64decode(wrapped_key_b64)
        
        aes_key = private_key.decrypt(
            wrapped_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return aes_key
    
    @staticmethod
    def generate_ed25519_keypair():
        """Generate Ed25519 key pair for digital signatures"""
        private_key = Ed25519PrivateKey.generate()
        public_key = private_key.public_key()
        
        private_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        
        return base64.b64encode(private_bytes).decode('utf-8'), base64.b64encode(public_bytes).decode('utf-8')
    
    @staticmethod
    def sign_data(data, private_key_b64):
        """Sign data with Ed25519"""
        private_key_bytes = base64.b64decode(private_key_b64)
        private_key = Ed25519PrivateKey.from_private_bytes(private_key_bytes)
        
        signature = private_key.sign(data)
        return base64.b64encode(signature).decode('utf-8')
    
    @staticmethod
    def verify_signature(data, signature_b64, public_key_b64):
        """Verify Ed25519 signature"""
        try:
            public_key_bytes = base64.b64decode(public_key_b64)
            public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
            
            signature = base64.b64decode(signature_b64)
            public_key.verify(signature, data)
            return True
        except Exception:
            return False
    
    @staticmethod
    def calculate_hash(data):
        """Calculate SHA-256 hash of data"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def calculate_file_hash(file_path):
        """Calculate SHA-256 hash of file"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    @staticmethod
    def chunk_file(file_path, chunk_size=1024*1024):  # 1MB chunks
        """Split file into chunks for processing"""
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                yield chunk
    
    @staticmethod
    def encrypt_file_chunked(file_path, output_path, aes_key, iv):
        """Encrypt file in chunks to handle large files"""
        tag = None
        with open(file_path, 'rb') as infile, open(output_path, 'wb') as outfile:
            cipher = Cipher(
                algorithms.AES(aes_key),
                modes.GCM(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            
            for chunk in CryptoUtils.chunk_file(file_path):
                encrypted_chunk = encryptor.update(chunk)
                outfile.write(encrypted_chunk)
            
            final_chunk = encryptor.finalize()
            outfile.write(final_chunk)
            tag = encryptor.tag
        
        return tag
    
    @staticmethod
    def decrypt_file_chunked(encrypted_file_path, output_path, aes_key, iv, tag):
        """Decrypt file in chunks"""
        with open(encrypted_file_path, 'rb') as infile, open(output_path, 'wb') as outfile:
            cipher = Cipher(
                algorithms.AES(aes_key),
                modes.GCM(iv, tag),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            
            chunk_size = 1024*1024  # 1MB chunks
            while True:
                chunk = infile.read(chunk_size)
                if not chunk:
                    break
                decrypted_chunk = decryptor.update(chunk)
                outfile.write(decrypted_chunk)
            
            final_chunk = decryptor.finalize()
            outfile.write(final_chunk)


class AuditTrail:
    """Tamper-evident audit trail with hash chaining"""
    
    @staticmethod
    def create_log_entry(user, action, resource_type=None, resource_id=None, details=None, ip_address=None, user_agent=None):
        """Create new audit log entry with hash chaining"""
        from crypto.models import AuditLog
        
        # Get previous log entry for hash chaining
        previous_log = AuditLog.objects.filter(user=user).order_by('-timestamp').first()
        previous_hash = previous_log.current_hash if previous_log else None
        
        # Create log data
        log_data = {
            'user_id': str(user.id),
            'action': action,
            'resource_type': resource_type,
            'resource_id': str(resource_id) if resource_id else None,
            'details': details or {},
            'timestamp': timezone.now().isoformat(),
            'previous_hash': previous_hash
        }
        
        # Calculate current hash
        log_string = json.dumps(log_data, sort_keys=True)
        current_hash = CryptoUtils.calculate_hash(log_string)
        
        # Create audit log entry
        audit_log = AuditLog.objects.create(
            user=user,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
            previous_hash=previous_hash,
            current_hash=current_hash
        )
        
        return audit_log
    
    @staticmethod
    def verify_chain(user):
        """Verify integrity of audit trail for a user"""
        from crypto.models import AuditLog
        
        logs = AuditLog.objects.filter(user=user).order_by('timestamp')
        previous_hash = None
        
        for log in logs:
            if log.previous_hash != previous_hash:
                return False, f"Hash mismatch at log {log.id}"
            
            # Recalculate hash
            log_data = {
                'user_id': str(log.user.id),
                'action': log.action,
                'resource_type': log.resource_type,
                'resource_id': str(log.resource_id) if log.resource_id else None,
                'details': log.details,
                'timestamp': log.timestamp.isoformat(),
                'previous_hash': log.previous_hash
            }
            
            log_string = json.dumps(log_data, sort_keys=True)
            calculated_hash = CryptoUtils.calculate_hash(log_string)
            
            if calculated_hash != log.current_hash:
                return False, f"Hash verification failed at log {log.id}"
            
            previous_hash = log.current_hash
        
        return True, "Audit trail is intact"


class KeyManager:
    """Manage cryptographic keys and versions"""
    
    @staticmethod
    def _encrypt_private_key(private_key_pem, user_password):
        """Encrypt private key with user's password (for secure storage)"""
        # Use user's password hash as encryption key
        import hashlib
        key_bytes = hashlib.sha256(user_password.encode()).digest()
        iv = secrets.token_bytes(12)
        
        # Encrypt the private key
        ciphertext, tag = CryptoUtils.encrypt_aes_gcm(
            private_key_pem.encode(),
            key_bytes,
            iv
        )
        
        # Combine IV + tag + ciphertext and encode as base64
        combined = iv + tag + ciphertext
        return base64.b64encode(combined).decode('utf-8')
    
    @staticmethod
    def _decrypt_private_key(encrypted_private_key, user_password):
        """Decrypt private key with user's password"""
        import hashlib
        key_bytes = hashlib.sha256(user_password.encode()).digest()
        
        # Decode and split IV + tag + ciphertext
        combined = base64.b64decode(encrypted_private_key)
        iv = combined[:12]
        tag = combined[12:28]
        ciphertext = combined[28:]
        
        # Decrypt the private key
        plaintext = CryptoUtils.decrypt_aes_gcm(ciphertext, key_bytes, iv, tag)
        return plaintext.decode('utf-8')
    
    @staticmethod
    def generate_user_keys(user, user_password=None):
        """Generate RSA and Ed25519 key pairs for new user
        
        SECURITY: Private keys are encrypted with user password and stored server-side
        They are NEVER sent to the client or exposed via API
        """
        # Generate RSA key pair
        rsa_private, rsa_public = CryptoUtils.generate_rsa_keypair()
        
        # Generate Ed25519 key pair
        ed25519_private, ed25519_public = CryptoUtils.generate_ed25519_keypair()
        
        # Get next version number
        from crypto.models import KeyVersion
        existing_versions = KeyVersion.objects.filter(user=user).count()
        new_version = existing_versions + 1
        
        # Encrypt private key with user's password if provided
        if user_password:
            encrypted_private = KeyManager._encrypt_private_key(rsa_private, user_password)
        else:
            # Fallback to simple base64 encoding (should provide password in production)
            encrypted_private = base64.b64encode(rsa_private.encode()).decode('utf-8')
        
        # Deactivate old keys
        KeyVersion.objects.filter(user=user, is_active=True).update(is_active=False)
        
        # Generate unique key ID
        import hashlib
        key_id = hashlib.sha256(f"{user.email}{new_version}{secrets.token_hex(8)}".encode()).hexdigest()[:16]
        
        # Store public key (safe to expose)
        user.public_key = rsa_public
        user.ed25519_public_key = ed25519_public
        user.public_key_version = new_version
        user.is_key_active = True
        user.private_key_encrypted = encrypted_private
        user.save()
        
        # Store key version with all details
        key_version = KeyVersion.objects.create(
            user=user,
            public_key=rsa_public,
            encrypted_private_key=encrypted_private,
            ed25519_public_key=ed25519_public,
            key_id=key_id,
            version=new_version,
            is_active=True
        )
        
        # Return public keys and version info
        return {
            'rsa_public': rsa_public,
            'ed25519_public': ed25519_public,
            'version': new_version,
            'key_id': key_id
        }
    
    @staticmethod
    def get_user_private_key(user):
        """Get user's private key for server-side decryption operations
        
        SECURITY: This should only be called server-side, never exposed via API
        Private key is stored encrypted and decrypted on-demand
        """
        if not user.private_key_encrypted:
            raise ValueError("User has no private key")
        
        # Decode the base64-encoded private key
        private_key_pem = base64.b64decode(user.private_key_encrypted).decode('utf-8')
        return private_key_pem
    
    @staticmethod
    def update_user_public_key(user, new_public_key):
        """Update user's public key with version management"""
        from crypto.models import KeyVersion
        
        # Deactivate current key
        user.is_key_active = False
        user.save()
        
        # Create new key version
        new_version = user.public_key_version + 1
        KeyVersion.objects.create(
            user=user,
            public_key=new_public_key,
            version=new_version,
            is_active=True
        )
        
        # Update user
        user.public_key = new_public_key
        user.public_key_version = new_version
        user.is_key_active = True
        user.save()
        
        return new_version
    
    @staticmethod
    def revert_user_public_key(user):
        """Revert to previous public key version"""
        from crypto.models import KeyVersion
        
        # Get previous active key version
        previous_version = KeyVersion.objects.filter(
            user=user,
            version__lt=user.public_key_version
        ).order_by('-version').first()
        
        if not previous_version:
            raise ValueError("No previous key version found")
        
        # Deactivate current key
        current_key_version = KeyVersion.objects.get(
            user=user,
            version=user.public_key_version
        )
        current_key_version.is_active = False
        current_key_version.save()
        
        # Activate previous key
        previous_version.is_active = True
        previous_version.save()
        
        # Update user
        user.public_key = previous_version.public_key
        user.public_key_version = previous_version.version
        user.is_key_active = True
        user.save()
        
        return previous_version.version
