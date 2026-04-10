#!/usr/bin/env python
import os
import sys
import django
import json

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.test import RequestFactory
from api.views import RegisterView
from api.models import User, Profile

print("Testing RegisterView directly...")

# Create request factory
factory = RequestFactory()

# Test data
test_data = {
    "username": "newuser456", 
    "first_name": "New",
    "last_name": "User", 
    "email": "newuser456@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
}

print(f"Data: {test_data}")

# Create POST request
request = factory.post(
    '/api/register/',
    data=json.dumps(test_data),
    content_type='application/json'
)

# Test the view
try:
    view = RegisterView()
    response = view.post(request)
    
    print(f"Response status: {response.status_code}")
    print(f"Response data: {response.data}")
    
    if response.status_code == 201:
        print("SUCCESS: User created successfully!")
        
        # Check if Profile was created
        try:
            user = User.objects.get(username='newuser456')
            profile = Profile.objects.filter(user=user).first()
            if profile:
                print(f"Profile created: {profile}")
            else:
                print("ERROR: Profile was not created!")
        except User.DoesNotExist:
            print("ERROR: User was not created!")
    else:
        print(f"ERROR: Status {response.status_code}")
        
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*50)

# Check existing users
print("Checking existing users...")
users = User.objects.all()
for user in users:
    print(f"  - {user.username} ({user.email})")

print("\nChecking existing profiles...")
profiles = Profile.objects.all()
for profile in profiles:
    print(f"  - {profile.user.username}")
