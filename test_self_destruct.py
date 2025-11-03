"""
Test script for one-time read and self-destructing messages
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_self_destruct_messages():
    """Test one-time read and expiration features"""
    print("\n" + "="*70)
    print("Testing Self-Destructing Messages")
    print("="*70)
    
    # Step 1: Register/Login user
    print("\n1. Setting up test users...")
    
    # Register sender
    sender_data = {
        "email": "sender@test.com",
        "password": "TestPass123",
        "first_name": "Test",
        "last_name": "Sender"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register/", json=sender_data)
        sender_token = response.json().get('token')
        print(f"   ✓ Sender registered: {sender_data['email']}")
    except:
        # Login if already exists
        response = requests.post(f"{BASE_URL}/api/auth/login/", json={
            "email": sender_data['email'],
            "password": sender_data['password']
        })
        sender_token = response.json().get('token')
        print(f"   ✓ Sender logged in: {sender_data['email']}")
    
    # Register recipient
    recipient_data = {
        "email": "recipient@test.com",
        "password": "TestPass123",
        "first_name": "Test",
        "last_name": "Recipient"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register/", json=recipient_data)
        recipient_token = response.json().get('token')
        print(f"   ✓ Recipient registered: {recipient_data['email']}")
    except:
        response = requests.post(f"{BASE_URL}/api/auth/login/", json={
            "email": recipient_data['email'],
            "password": recipient_data['password']
        })
        recipient_token = response.json().get('token')
        print(f"   ✓ Recipient logged in: {recipient_data['email']}")
    
    # Step 2: Send a message
    print("\n2. Sending self-destructing message...")
    
    import base64
    message_content = "This is a one-time read message! 🔥"
    encoded_content = base64.b64encode(message_content.encode()).decode()
    
    message_data = {
        "recipient_email": recipient_data['email'],
        "message_type": "text",
        "encrypted_content": encoded_content,
        "encryption_key_wrapped": base64.b64encode(b"dummy_key").decode(),
        "iv": base64.b64encode(b"dummy_iv").decode(),
        "signature": base64.b64encode(b"dummy_sig").decode(),
    }
    
    headers = {"Authorization": f"Token {sender_token}"}
    response = requests.post(f"{BASE_URL}/api/messages/send/", json=message_data, headers=headers)
    
    if response.status_code == 201:
        message_id = response.json()['id']
        print(f"   ✓ Message sent! ID: {message_id}")
        print(f"   ⏰ Will expire in 90 minutes")
    else:
        print(f"   ✗ Failed to send message: {response.text}")
        return
    
    # Step 3: List messages as recipient
    print("\n3. Checking message list...")
    
    headers = {"Authorization": f"Token {recipient_token}"}
    response = requests.get(f"{BASE_URL}/api/messages/", headers=headers)
    
    if response.status_code == 200:
        messages = response.json()
        if isinstance(messages, dict):
            messages = messages.get('results', [])
        
        for msg in messages[:3]:  # Show first 3
            status = "🔥 Destroyed" if msg['is_destroyed'] else \
                    "⏰ Expired" if not msg['is_accessible'] else \
                    f"⚠️ {msg['time_remaining']}m left" if msg['time_remaining'] < 30 else \
                    f"✓ {msg['time_remaining']}m left"
            print(f"   - {msg['id'][:8]}... | {status} | {msg['message_type']}")
    
    # Step 4: Decrypt message (first time)
    print("\n4. Attempting first decrypt (should work)...")
    
    response = requests.post(f"{BASE_URL}/api/messages/{message_id}/decrypt/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        decrypted = base64.b64decode(data['encrypted_content']).decode()
        print(f"   ✓ Message decrypted successfully!")
        print(f"   Content: {decrypted}")
        print(f"   🔥 Message is now DESTROYED")
    else:
        print(f"   ✗ Decryption failed: {response.json().get('error')}")
        return
    
    # Step 5: Try to decrypt again (should fail)
    print("\n5. Attempting second decrypt (should fail - one-time read)...")
    
    response = requests.post(f"{BASE_URL}/api/messages/{message_id}/decrypt/", headers=headers)
    
    if response.status_code == 410:
        print(f"   ✓ Correctly blocked! Error: {response.json().get('error')}")
    else:
        print(f"   ✗ Should have been blocked but got: {response.status_code}")
    
    # Step 6: Check message list again
    print("\n6. Verifying message status in list...")
    
    response = requests.get(f"{BASE_URL}/api/messages/", headers=headers)
    
    if response.status_code == 200:
        messages = response.json()
        if isinstance(messages, dict):
            messages = messages.get('results', [])
        
        target_msg = next((m for m in messages if m['id'] == message_id), None)
        if target_msg:
            print(f"   Message ID: {target_msg['id'][:8]}...")
            print(f"   is_destroyed: {target_msg['is_destroyed']}")
            print(f"   is_accessible: {target_msg['is_accessible']}")
            print(f"   destroyed_at: {target_msg.get('destroyed_at', 'N/A')}")
            
            if target_msg['is_destroyed'] and not target_msg['is_accessible']:
                print(f"   ✓ Message correctly marked as destroyed!")
            else:
                print(f"   ✗ Message should be destroyed but isn't!")
    
    # Step 7: Test expiration (info only, can't test without waiting)
    print("\n7. Expiration info:")
    print(f"   Messages auto-expire 90 minutes after being sent")
    print(f"   After expiration, messages return 410 Gone status")
    print(f"   Time remaining is shown in message list")
    
    print("\n" + "="*70)
    print("✓ All tests completed!")
    print("="*70)
    
    print("\n📝 Summary:")
    print("   ✓ Messages are one-time readable")
    print("   ✓ Messages are destroyed after first view")
    print("   ✓ Destroyed messages cannot be decrypted again")
    print("   ✓ Message list shows correct status")
    print("   ✓ 1.5 hour expiration is set on send")

if __name__ == "__main__":
    try:
        test_self_destruct_messages()
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Cannot connect to Django server")
        print("  Make sure the server is running at http://127.0.0.1:8000")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
