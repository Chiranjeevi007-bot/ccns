# Testing the Key Management System

## Quick Start Guide

### Prerequisites
1. Backend server running on `http://127.0.0.1:8000/`
2. Frontend server running on `http://localhost:3000/`
3. Email console backend configured (development mode)

### Test Scenario 1: New User Registration with Key Generation

1. **Register a new user:**
   - Go to `http://localhost:3000/register`
   - Fill in:
     - Email: `test@example.com`
     - Password: `SecurePass123`
     - First Name: `Test`
     - Last Name: `User`
   - Click "Register"

2. **Check backend console for email:**
   - Look for email output showing "Key Version 1"
   - Should display RSA and Ed25519 public keys
   - Note the Key ID

3. **Verify database:**
   ```bash
   # In backend terminal
   python manage.py shell
   ```
   ```python
   from users.models import User
   from crypto.models import KeyVersion
   
   user = User.objects.get(email='test@example.com')
   print(f"User version: {user.public_key_version}")
   
   keys = KeyVersion.objects.filter(user=user)
   for key in keys:
       print(f"Version {key.version}, Active: {key.is_active}, ID: {key.key_id}")
   ```

### Test Scenario 2: Generate Additional Key Pairs

1. **Login and go to Key Manager:**
   - Login with `test@example.com` / `SecurePass123`
   - Navigate to Key Manager page

2. **Enter password to view keys:**
   - Enter password when prompted
   - Should see current key information

3. **Generate new keys:**
   - Click "Generate New Keys" button
   - Enter password: `SecurePass123`
   - Should see success toast: "Key Version 2 sent to your email!"

4. **Check email console:**
   - Look for new email with "Key Version 2"
   - Verify it contains new public keys

5. **Verify key versions list:**
   - Should see both Key 1 and Key 2 in the list
   - Key 2 should be marked as "Active"
   - Key 1 should show as inactive

### Test Scenario 3: Select Key for Decryption

1. **Go to Inbox:**
   - Navigate to Inbox page
   - Should see key version selector dropdown

2. **Check dropdown options:**
   - Dropdown should show:
     - "Key 2 (Active)"
     - "Key 1"
   - Key 2 should be selected by default

3. **Select a message:**
   - Click on any encrypted message
   - Message details panel appears

4. **Try decryption with Key 2:**
   - Ensure "Key 2" is selected in dropdown
   - Click "Decrypt Message"
   - Enter password: `SecurePass123`
   - Should see decrypted content

5. **Try decryption with Key 1:**
   - Select "Key 1" from dropdown
   - Click "Decrypt Message"
   - Enter password: `SecurePass123`
   - Should decrypt with older key

### Test Scenario 4: Error Handling

1. **Wrong password for key generation:**
   - Click "Generate New Keys"
   - Enter wrong password: `WrongPass`
   - Should see error: "Invalid password"

2. **Wrong password for decryption:**
   - Select a message
   - Click "Decrypt Message"
   - Enter wrong password
   - Should see error: "Invalid password"

3. **No key version selected:**
   - Manually clear key version selection (shouldn't be possible in UI)
   - Try to decrypt
   - Should see error: "Please select a key version"

### Test Scenario 5: Audit Trail

1. **Check audit logs:**
   - Go to Settings or Audit Log page
   - Should see entries for:
     - `key_generate` - When Key 2 was generated
     - `key_decrypt` - When private key was retrieved

2. **Verify audit details:**
   - Each entry should have:
     - Action type
     - Timestamp
     - IP address
     - User agent
     - Details (version, key_id)

### Test Scenario 6: Multiple Key Versions

1. **Generate Key 3:**
   - Click "Generate New Keys" again
   - Enter password
   - Check email for "Key Version 3"

2. **Verify key states:**
   - Key 3 should be active
   - Key 1 and Key 2 should be inactive
   - All three should be in dropdown

3. **Test decryption with each key:**
   - Select Key 1, decrypt a message
   - Select Key 2, decrypt a message  
   - Select Key 3, decrypt a message
   - All should work correctly

### API Testing with cURL

1. **Generate new key pair:**
   ```bash
   curl -X POST http://127.0.0.1:8000/api/keys/generate/ \
     -H "Authorization: Token YOUR_TOKEN_HERE" \
     -H "Content-Type: application/json" \
     -d '{"password":"SecurePass123"}'
   ```

2. **Get key versions:**
   ```bash
   curl -X GET http://127.0.0.1:8000/api/keys/versions/ \
     -H "Authorization: Token YOUR_TOKEN_HERE"
   ```

3. **Decrypt private key:**
   ```bash
   curl -X POST http://127.0.0.1:8000/api/keys/decrypt/ \
     -H "Authorization: Token YOUR_TOKEN_HERE" \
     -H "Content-Type: application/json" \
     -d '{"key_version":2,"password":"SecurePass123"}'
   ```

### Expected Behaviors

#### Email Outputs
```
Subject: CCNS - Your Public Key (Version 1)
Body:
Your account has been created successfully!

Public Key (Version 1):
Key ID: abc123def456
-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...
-----END PUBLIC KEY-----

Ed25519 Public Key:
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA...
-----END PUBLIC KEY-----
```

```
Subject: CCNS - New Public Key Generated (Version 2)
Body:
A new public key has been generated for your account:

Version: 2
Key ID: xyz789ghi012

Public Key:
-----BEGIN PUBLIC KEY-----
...
-----END PUBLIC KEY-----
```

#### Key Manager UI
- Password verification screen on first access
- "Generate New Keys" button (no longer uses CryptoContext.generateKeys)
- Key versions list showing all versions with status
- Current active key highlighted

#### Inbox UI
- Key version dropdown before decrypt button
- Shows "Key X (Active)" for active key
- Shows "Key X" for inactive keys
- Decrypt button disabled until key selected

### Troubleshooting

#### Keys not generating
- Check backend console for errors
- Verify password is correct
- Check migrations are applied: `python manage.py migrate`

#### Email not showing
- Ensure EMAIL_BACKEND is set to console in settings.py
- Check backend console output for email content

#### Decryption failing
- Verify password is correct
- Check that key version exists in database
- Look at backend logs for encryption/decryption errors

#### Dropdown not showing keys
- Check API response: `/api/keys/versions/`
- Verify user is authenticated
- Check browser console for errors

### Database Queries for Debugging

```python
# Check user's current key version
from users.models import User
user = User.objects.get(email='test@example.com')
print(f"Current version: {user.public_key_version}")

# List all key versions
from crypto.models import KeyVersion
keys = KeyVersion.objects.filter(user=user).order_by('version')
for k in keys:
    print(f"V{k.version}: Active={k.is_active}, ID={k.key_id}, Created={k.created_at}")

# Check audit logs
from crypto.models import AuditLog
logs = AuditLog.objects.filter(user=user, action__contains='key').order_by('-timestamp')
for log in logs:
    print(f"{log.timestamp}: {log.action} - {log.details}")
```

### Success Criteria

✅ User receives Key Version 1 email on registration
✅ User can generate additional key pairs (Key 2, 3, etc.)
✅ Each new key deactivates previous keys
✅ Dropdown shows all key versions with active status
✅ Default selection is latest active key
✅ User can decrypt messages with any key version
✅ Password verification required for all key operations
✅ Audit logs track all key operations
✅ Email console shows public keys for each version
✅ Frontend properly calls handleGenerateNewKeys (not CryptoContext.generateKeys)

### Performance Testing

1. **Generate 10 key versions:**
   - Time each generation
   - Should complete in < 2 seconds each

2. **Decrypt with different keys:**
   - Measure decryption time
   - Should be near-instant for key retrieval

3. **Load key versions list:**
   - Test with 50+ versions
   - List should load quickly

### Security Testing

1. **Try wrong password:** Should fail with 401
2. **Try without authentication:** Should fail with 401
3. **Try to access another user's keys:** Should fail with 404
4. **Check encrypted data format:** Should not be readable
5. **Verify audit trail:** All operations logged

## Next Steps

After successful testing:
1. Implement actual RSA decryption in frontend using Web Crypto API
2. Add key rotation policy (auto-generate after X days)
3. Add key backup/export functionality
4. Implement key recovery mechanism
5. Add 2FA for key operations
6. Set up production email backend (SMTP)
7. Add key expiration dates
8. Implement key revocation
