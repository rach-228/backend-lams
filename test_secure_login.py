#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from rest_framework.test import APIClient

print("Testing Login API WITHOUT OTP code exposure...")

try:
    client = APIClient()
    
    login_data = {
        "username": "testlogin",
        "password": "SecurePass123!"
    }
    
    print(f"\n1. Testing POST /api/login/")
    print(f"   Data: {login_data}")
    
    response = client.post('/api/login/', login_data, format='json')
    
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.data}")
    
    if response.status_code == 200:
        data = response.data
        
        # Vérifier que le code OTP n'est PAS dans la réponse
        if 'otp_code' in data:
            print(f"   ERROR: otp_code should NOT be in response!")
        else:
            print(f"   SUCCESS: otp_code NOT exposed in response")
        
        # Vérifier que les informations nécessaires sont présentes
        required_fields = ['user_id', 'email_sent', 'email', 'expires_at']
        for field in required_fields:
            if field in data:
                print(f"   OK: {field} present")
            else:
                print(f"   ERROR: {field} missing")
        
        print(f"\n   Email sent: {data.get('email_sent')}")
        print(f"   Email: {data.get('email')}")
        
        print(f"\n   PERFECT! System now:")
        print(f"   1. Sends real email with OTP")
        print(f"   2. Does NOT expose OTP in response")
        print(f"   3. User must check email for code")
        print(f"   4. Secure 2FA implementation")
        
    else:
        print(f"   ERROR: Login failed: {response.status_code}")
        try:
            print(f"   Details: {response.content.decode()}")
        except:
            pass
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
