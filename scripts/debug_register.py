#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User, Profile
from api.serializers import RegisterSerializer

print("Testing user creation step by step...")

# Test data
test_data = {
    "username": "debuguser789", 
    "first_name": "Debug",
    "last_name": "User", 
    "email": "debuguser789@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
}

print(f"Test data: {test_data}")

try:
    # Step 1: Test serializer
    print("\n1. Testing serializer...")
    serializer = RegisterSerializer(data=test_data)
    if serializer.is_valid():
        print("   OK: Serializer valid")
    else:
        print("   ERROR: Serializer errors:", serializer.errors)
        exit(1)
    
    # Step 2: Test user creation
    print("\n2. Testing user creation...")
    user = serializer.save()
    print(f"   OK: User created: {user.username} (ID: {user.id})")
    
    # Step 3: Test profile creation
    print("\n3. Testing profile creation...")
    try:
        profile = Profile.objects.create(
            user=user,
            is_mentor=False,
            total_points=0,
            followers_count=0
        )
        print(f"   OK: Profile created: {profile}")
    except Exception as e:
        print(f"   ERROR: Profile creation failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Try to delete the user to clean up
        user.delete()
        exit(1)
    
    print("\nSUCCESS: All steps successful!")
    
    # Clean up
    profile.delete()
    user.delete()
    print("Test data cleaned up")
    
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*50)
print("Checking for orphaned users (users without profiles)...")

orphaned_users = []
for user in User.objects.all():
    try:
        profile = user.profile
    except Profile.DoesNotExist:
        orphaned_users.append(user)

if orphaned_users:
    print(f"Found {len(orphaned_users)} users without profiles:")
    for user in orphaned_users:
        print(f"  - {user.username} (ID: {user.id})")
        
    print("\nCreating missing profiles...")
    for user in orphaned_users:
        try:
            Profile.objects.create(
                user=user,
                is_mentor=False,
                total_points=0,
                followers_count=0
            )
            print(f"OK: Created profile for {user.username}")
        except Exception as e:
            print(f"ERROR: Failed to create profile for {user.username}: {e}")
else:
    print("OK: All users have profiles")
