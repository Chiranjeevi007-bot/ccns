"""
Test script to verify key management implementation
Run this after starting the Django server
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_registration():
    """Test user registration and key generation"""
    print("\n=== Testing User Registration ===")
    
    data = {
        "email": "testuser@example.com",
        "password": "SecurePass123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    response = requests.post(f"{BASE_URL}/api/auth/register/", json=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 201:
        result = response.json()
        print(f"✓ Registration successful")
        print(f"  User: {result['user']['email']}")
        print(f"  Token: {result['token'][:20]}...")
        print(f"  Message: {result['message']}")
        return result['token']
    else:
        print(f"✗ Registration failed: {response.text}")
        return None

def test_key_versions(token):
    """Test fetching key versions"""
    print("\n=== Testing Key Versions List ===")
    
    headers = {"Authorization": f"Token {token}"}
    response = requests.get(f"{BASE_URL}/api/keys/versions/", headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        versions = response.json()
        print(f"✓ Found {len(versions)} key version(s)")
        for kv in versions:
            print(f"  - Version {kv['version']}: Active={kv['is_active']}, Key ID={kv.get('key_id', 'N/A')}")
        return versions
    else:
        print(f"✗ Failed to fetch key versions: {response.text}")
        return []

def test_generate_new_key(token, password):
    """Test generating a new key pair"""
    print("\n=== Testing New Key Generation ===")
    
    headers = {"Authorization": f"Token {token}"}
    data = {"password": password}
    
    response = requests.post(f"{BASE_URL}/api/keys/generate/", json=data, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Key generation successful")
        print(f"  Version: {result['version']}")
        print(f"  Key ID: {result['key_id']}")
        print(f"  Message: {result['message']}")
        return result
    else:
        print(f"✗ Key generation failed: {response.text}")
        return None

def test_decrypt_key(token, password, key_version):
    """Test decrypting a private key"""
    print(f"\n=== Testing Key Decryption (Version {key_version}) ===")
    
    headers = {"Authorization": f"Token {token}"}
    data = {
        "password": password,
        "key_version": key_version
    }
    
    response = requests.post(f"{BASE_URL}/api/keys/decrypt/", json=data, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Key decryption successful")
        print(f"  Version: {result['version']}")
        print(f"  Key ID: {result['key_id']}")
        print(f"  Private key: {result['private_key'][:80]}...")
        return result
    else:
        print(f"✗ Key decryption failed: {response.text}")
        return None

def test_wrong_password(token, wrong_password, key_version):
    """Test with wrong password (should fail)"""
    print(f"\n=== Testing Wrong Password (Should Fail) ===")
    
    headers = {"Authorization": f"Token {token}"}
    data = {
        "password": wrong_password,
        "key_version": key_version
    }
    
    response = requests.post(f"{BASE_URL}/api/keys/decrypt/", json=data, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 401:
        print(f"✓ Correctly rejected wrong password")
        print(f"  Error: {response.json().get('error')}")
    else:
        print(f"✗ Should have rejected wrong password but got: {response.text}")

def main():
    """Run all tests"""
    print("=" * 60)
    print("Key Management System - Test Suite")
    print("=" * 60)
    
    # Test 1: Register a new user
    token = test_registration()
    if not token:
        print("\n✗ Cannot continue without token")
        return
    
    # Test 2: Check initial key versions
    versions = test_key_versions(token)
    if not versions:
        print("\n✗ No key versions found")
        return
    
    # Test 3: Decrypt the initial key
    test_decrypt_key(token, "SecurePass123", 1)
    
    # Test 4: Generate a second key
    test_generate_new_key(token, "SecurePass123")
    
    # Test 5: Check updated key versions
    versions = test_key_versions(token)
    
    # Test 6: Decrypt the new key
    if len(versions) >= 2:
        test_decrypt_key(token, "SecurePass123", 2)
    
    # Test 7: Try decrypting with wrong password
    test_wrong_password(token, "WrongPassword", 1)
    
    # Test 8: Generate a third key
    print("\n=== Generating Third Key ===")
    test_generate_new_key(token, "SecurePass123")
    
    # Test 9: Final key versions check
    versions = test_key_versions(token)
    
    print("\n" + "=" * 60)
    print("✓ All tests completed!")
    print("=" * 60)
    print(f"\nFinal state: {len(versions)} key versions")
    print("Check your Django console for email outputs")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Cannot connect to Django server")
        print("  Make sure the server is running at http://127.0.0.1:8000")
    except Exception as e:
        print(f"\n✗ Error: {e}")
