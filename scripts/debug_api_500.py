#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from rest_framework.test import APIClient
from api.models import User

print("Testing API endpoints to find 500 error...")

try:
    client = APIClient()
    
    # Test login pour obtenir un token
    login_data = {'username': 'alice', 'password': 'SecurePass123!'}
    login_response = client.post('/api/login/', login_data, format='json')
    
    if login_response.status_code == 200:
        user_id = login_response.data['user_id']
        
        # Créer un token manuellement pour le test
        from rest_framework_simplejwt.tokens import RefreshToken
        user = User.objects.get(username='alice')
        refresh = RefreshToken.for_user(user)
        token = str(refresh.access_token)
        
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        print(f"Token created for alice")
        
        # Tester chaque endpoint
        endpoints = [
            ('/api/profile/me/', 'Profile Me'),
            ('/api/feed/', 'Feed'),
            ('/api/posts/create/', 'Create Post'),
            ('/api/upload-photo/', 'Upload Photo'),
        ]
        
        for endpoint, name in endpoints:
            print(f"\nTesting {name}: {endpoint}")
            
            if endpoint == '/api/posts/create/':
                # POST request
                response = client.post(endpoint, {'caption': 'Test post'}, format='json')
            elif endpoint == '/api/upload-photo/':
                # Skip pour le moment (nécessite un fichier)
                print(f"   Skipping {name} (needs file)")
                continue
            else:
                # GET request
                response = client.get(endpoint)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 500:
                print(f"   ❌ ERROR 500 FOUND!")
                try:
                    print(f"   Response: {response.content.decode()}")
                except:
                    pass
            elif response.status_code >= 400:
                print(f"   ⚠️ Client error: {response.content.decode()}")
            else:
                print(f"   ✅ OK")
                
    else:
        print(f"Login failed: {login_response.status_code}")
        
except Exception as e:
    print(f"Test error: {e}")
    import traceback
    traceback.print_exc()
