#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.serializers import RegisterSerializer

# Test data
test_data = {
    "username": "testuser123", 
    "first_name": "Test",
    "last_name": "User", 
    "email": "test123@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
}

print("Testing RegisterSerializer...")
print(f"Data: {test_data}")

serializer = RegisterSerializer(data=test_data)
if serializer.is_valid():
    print("OK: Serializer is valid!")
    try:
        user = serializer.save()
        print(f"OK: User created: {user.username}")
    except Exception as e:
        print(f"ERROR: Error creating user: {e}")
else:
    print("ERROR: Serializer errors:")
    for field, errors in serializer.errors.items():
        print(f"  {field}: {errors}")

print("\n" + "="*50)

# Test with simple password
simple_data = {
    "username": "simpleuser",
    "first_name": "Simple",
    "last_name": "User",
    "email": "simple@example.com", 
    "password": "password123",
    "password2": "password123"
}

print("Testing with simple password...")
print(f"Data: {simple_data}")

serializer2 = RegisterSerializer(data=simple_data)
if serializer2.is_valid():
    print("OK: Simple password is valid")
else:
    print("ERROR: Simple password errors:")
    for field, errors in serializer2.errors.items():
        print(f"  {field}: {errors}")
