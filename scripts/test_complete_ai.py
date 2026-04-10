#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from api.models import User, Photo, Post, Evaluation
from django.core.files.uploadedfile import SimpleUploadedFile

print("Testing complete AI evaluation system...")

try:
    client = APIClient()
    user = User.objects.get(username='alice')
    refresh = RefreshToken.for_user(user)
    token = str(refresh.access_token)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    
    # Créer une photo test
    image_content = b'fake_image_content_for_testing'
    test_image = SimpleUploadedFile("test_complete_ai.jpg", image_content, content_type="image/jpeg")
    
    # Upload photo
    upload_data = {'photo': test_image}
    upload_response = client.post('/api/upload-photo/', upload_data, format='multipart')
    
    if upload_response.status_code == 201:
        photo_result = upload_response.json()
        photo_id = photo_result['id']
        print(f"Photo uploaded: ID {photo_id}")
        
        # Créer le post
        post_data = {
            'photo': photo_id,
            'caption': 'Test complete AI evaluation #ai #style'
        }
        
        post_response = client.post('/api/posts/create/', post_data, format='json')
        
        if post_response.status_code == 201:
            post_result = post_response.json()
            print(f"Post created: ID {post_result['id']}")
            print(f"Caption: {post_result.get('caption', 'No caption')}")
            
            # Vérifier le score IA
            if post_result.get('ai_score'):
                ai_score = post_result['ai_score']
                print(f"AI Score: {ai_score.get('score', 0)}/100")
                print(f"Style: {ai_score.get('style', 'Unknown')}")
                
                # Vérifier si le score est 0 (pas de détection) ou >0 (détection réussie)
                if ai_score.get('score', 0) == 0:
                    print("Status: No clothing detected (score = 0)")
                else:
                    print("Status: Clothing detected and evaluated")
            else:
                print("No AI score in response")
            
            print(f"Full response keys: {list(post_result.keys())}")
            
            # Tester le système d'évaluation directement
            print("\nTesting evaluation system directly...")
            from api.ai.evaluate_style import evaluate_image_style
            
            # Simuler une évaluation sur une image qui n'existe pas
            test_result = evaluate_image_style("non_existent_image.jpg")
            print(f"Direct evaluation test: {test_result.get('success', False)}")
            if not test_result.get('success'):
                print(f"Expected error: {test_result.get('error', 'Unknown')}")
                
        else:
            print(f"Post creation failed: {post_response.status_code}")
            print(f"Response: {post_response.content.decode()}")
    else:
        print(f"Photo upload failed: {upload_response.status_code}")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
