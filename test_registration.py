"""
Test script to verify registration endpoint is working
"""
import requests
import json

BASE_URL = 'http://127.0.0.1:8000'

def test_registration():
    """Test user registration"""
    
    # Test data
    test_user = {
        'email': 'test@example.com',
        'password': 'testpass123',
        'first_name': 'Test',
        'last_name': 'User'
    }
    
    print("Testing registration endpoint...")
    print(f"POST {BASE_URL}/api/auth/register/")
    print(f"Data: {json.dumps(test_user, indent=2)}")
    print("-" * 50)
    
    try:
        response = requests.post(
            f'{BASE_URL}/api/auth/register/',
            json=test_user,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 201:
            print("\n✓ Registration successful!")
            return True
        else:
            print("\n✗ Registration failed!")
            return False
            
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        return False

if __name__ == '__main__':
    test_registration()
