#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import authenticate
from api.models import User, Profile, EmailOTP
from rest_framework_simplejwt.tokens import RefreshToken

print("Testing basic authentication...")

try:
    # Test 1: User authentication
    print("\n1. Testing user authentication...")
    user = authenticate(username="testlogin", password="SecurePass123!")
    
    if user:
        print(f"   OK: User authenticated: {user.username}")
    else:
        print("   ERROR: Authentication failed")
        exit(1)
    
    # Test 2: Profile access
    print("\n2. Testing profile access...")
    try:
        profile, created = Profile.objects.get_or_create(
            user=user,
            defaults={
                'is_mentor': False,
                'total_points': 0,
                'followers_count': 0
            }
        )
        if created:
            print(f"   OK: Profile created for {user.username}")
        else:
            print(f"   OK: Profile exists for {user.username}")
    except Exception as e:
        print(f"   ERROR: Profile access failed: {e}")
        exit(1)
    
    # Test 3: JWT token generation
    print("\n3. Testing JWT token generation...")
    try:
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        print(f"   OK: JWT tokens generated")
        print(f"   Access token length: {len(access_token)} chars")
    except Exception as e:
        print(f"   ERROR: JWT generation failed: {e}")
        exit(1)
    
    # Test 4: Check existing users
    print("\n4. Checking existing users...")
    users = User.objects.all()
    print(f"   Total users: {users.count()}")
    
    for user in users[:3]:  # Show first 3
        try:
            profile = user.profile
            print(f"   - {user.username}: Profile OK")
        except Profile.DoesNotExist:
            print(f"   - {user.username}: Missing Profile!")
    
    print("\n✅ Basic authentication test PASSED!")
    print("\n📋 Ready for frontend testing:")
    print("   1. Login: POST /api/login/")
    print("   2. OTP: Backend sends email automatically")
    print("   3. Verify: POST /api/verify-otp/")
    print("   4. Dashboard: GET /api/profile/me/")
    print("   5. Feed: GET /api/feed/")
    
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
