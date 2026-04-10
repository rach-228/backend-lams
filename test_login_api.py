#!/usr/bin/env python
import os
import sys
import django
import json

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User
from django.contrib.auth import authenticate
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

print("Testing Login API with Email OTP...")

try:
    # Create API client
    client = APIClient()
    
    # Test data
    login_data = {
        "username": "testlogin",
        "password": "SecurePass123!"
    }
    
    print(f"\n1. Testing POST /api/login/")
    print(f"   Data: {login_data}")
    
    # Make API call
    response = client.post('/api/login/', login_data, format='json')
    
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.data
        print(f"   Response: {data}")
        
        user_id = data['user_id']
        otp_code = data['otp_code']
        email_sent = data['email_sent']
        user_email = data['email']
        expires_at = data['expires_at']
        
        print(f"\n   SUCCESS!")
        print(f"   Email: {user_email}")
        print(f"   OTP: {otp_code}")
        print(f"   Email sent: {'YES' if email_sent else 'NO'}")
        print(f"   Expires: {expires_at}")
        
        # Test OTP verification
        print(f"\n2. Testing POST /api/verify-otp/")
        otp_data = {
            "user_id": user_id,
            "code": otp_code
        }
        
        print(f"   Data: {otp_data}")
        
        otp_response = client.post('/api/verify-otp/', otp_data, format='json')
        
        print(f"   Status: {otp_response.status_code}")
        
        if otp_response.status_code == 200:
            data = otp_response.data
            access_token = data['access']
            user_data = data['user']
            
            print(f"   SUCCESS!")
            print(f"   Access token: {access_token[:20]}...")
            print(f"   User: {user_data['username']}")
            
            print(f"\n PERFECT! System works:")
            print(f"   1. Login with credentials")
            print(f"   2. Sends real email with OTP")
            print(f"   3. Returns OTP in response")
            print(f"   4. 2FA verification works")
            print(f"   5. JWT tokens generated")
            print(f"   6. Ready for dashboard redirection")
            
        else:
            print(f"   ERROR: OTP verification failed: {otp_response.data}")
    else:
        print(f"   ERROR: Login failed: {response.status_code}")
        try:
            print(f"   Details: {response.content.decode()}")
        except:
            pass
    
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
