#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.test import RequestFactory
from api.views import LoginView, VerifyOTPView, MyProfileView
from api.models import User, Profile, EmailOTP
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

print("Testing Login + OTP + Profile flow...")

# Create request factory
factory = RequestFactory()

# Test data
login_data = {
    "username": "kiki",  # Utilisateur existant
    "password": "password123"  # Mot de passe existant
}

print(f"Login data: {login_data}")

try:
    # Step 1: Test Login
    print("\n1. Testing Login...")
    login_request = factory.post('/api/login/', data=login_data)
    login_view = LoginView()
    login_response = login_view.post(login_request)
    
    print(f"   Login response status: {login_response.status_code}")
    print(f"   Login response data: {login_response.data}")
    
    if login_response.status_code != 200:
        print("   ERROR: Login failed")
        exit(1)
    
    user_id = login_response.data['user_id']
    print(f"   User ID: {user_id}")
    
    # Step 2: Check if OTP was created
    print("\n2. Checking OTP creation...")
    try:
        otp = EmailOTP.objects.filter(user_id=user_id, is_used=False).first()
        if otp:
            print(f"   OK: OTP created: {otp.code} (expires: {otp.expires_at})")
        else:
            print("   ERROR: No OTP found")
            exit(1)
    except Exception as e:
        print(f"   ERROR checking OTP: {e}")
        exit(1)
    
    # Step 3: Test OTP Verification
    print("\n3. Testing OTP verification...")
    otp_data = {
        "user_id": user_id,
        "code": otp.code
    }
    
    otp_request = factory.post('/api/verify-otp/', data=otp_data)
    otp_view = VerifyOTPView()
    otp_response = otp_view.post(otp_request)
    
    print(f"   OTP verification status: {otp_response.status_code}")
    print(f"   OTP verification data keys: {list(otp_response.data.keys())}")
    
    if otp_response.status_code != 200:
        print(f"   ERROR: OTP verification failed: {otp_response.data}")
        exit(1)
    
    access_token = otp_response.data['access']
    refresh_token = otp_response.data['refresh']
    user_data = otp_response.data['user']
    
    print(f"   OK: Tokens generated")
    print(f"   User data: {user_data}")
    
    # Step 4: Test Profile access
    print("\n4. Testing Profile access...")
    
    # Create authenticated request
    profile_request = factory.get('/api/profile/me/')
    profile_request.META['HTTP_AUTHORIZATION'] = f'Bearer {access_token}'
    
    profile_view = MyProfileView()
    profile_response = profile_view.get(profile_request)
    
    print(f"   Profile response status: {profile_response.status_code}")
    print(f"   Profile data keys: {list(profile_response.data.keys())}")
    
    if profile_response.status_code != 200:
        print(f"   ERROR: Profile access failed: {profile_response.data}")
        exit(1)
    
    print(f"   OK: Profile loaded for {profile_response.data.get('username')}")
    print(f"   Followers: {profile_response.data.get('followers', 0)}")
    print(f"   Following: {profile_response.data.get('following', 0)}")
    print(f"   Posts: {len(profile_response.data.get('posts', []))}")
    
    print("\n✅ SUCCESS: Login + OTP + Profile flow works perfectly!")
    
except Exception as e:
    print(f"❌ CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
