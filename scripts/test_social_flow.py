#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from rest_framework.test import APIClient
from api.models import User, Post

print("Testing Complete Social Media Flow...")

try:
    client = APIClient()
    
    # Test users
    users = {
        'alice': {'username': 'alice', 'password': 'SecurePass123!'},
        'bob': {'username': 'bob', 'password': 'SecurePass123!'}
    }
    
    print("\n1. Testing User Login...")
    tokens = {}
    
    for user_name, user_data in users.items():
        # Login
        login_response = client.post('/api/login/', user_data, format='json')
        if login_response.status_code == 200:
            user_id = login_response.data['user_id']
            print(f"   {user_name}: Login OK (ID: {user_id})")
            
            # OTP verification (simulé)
            # En vrai, il faudrait vérifier l'email, mais pour le test on va créer un token direct
            from rest_framework_simplejwt.tokens import RefreshToken
            user = User.objects.get(username=user_data['username'])
            refresh = RefreshToken.for_user(user)
            tokens[user_name] = str(refresh.access_token)
            print(f"   {user_name}: Token generated")
        else:
            print(f"   {user_name}: Login failed")
    
    print("\n2. Testing Photo Upload...")
    # Test avec Alice
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens["alice"]}')
    
    # Simuler un upload de photo (pour le test, on va créer une photo simple)
    import io
    from django.core.files.uploadedfile import SimpleUploadedFile
    
    # Créer une image test
    image_content = b'fake_image_content_for_testing'
    test_image = SimpleUploadedFile("test.jpg", image_content, content_type="image/jpeg")
    
    upload_data = {
        'photo': test_image,
        'caption': 'Mon premier post #style #fashion'
    }
    
    upload_response = client.post('/api/upload-photo/', upload_data, format='multipart')
    if upload_response.status_code == 201:
        photo_id = upload_response.data['id']
        print(f"   Alice: Photo uploaded (ID: {photo_id})")
        
        # Créer le post
        post_data = {
            'photo': photo_id,
            'caption': 'Mon premier post #style #fashion'
        }
        
        post_response = client.post('/api/posts/create/', post_data, format='json')
        if post_response.status_code == 201:
            post_data = post_response.data
            print(f"   Alice: Post created (ID: {post_data['id']})")
            
            # Vérifier si l'évaluation IA est présente
            if 'ai_score' in post_data:
                ai_score = post_data['ai_score']
                print(f"   Alice: AI Score: {ai_score.get('score', 0)}/100 ({ai_score.get('style', 'Unknown')})")
            else:
                print("   Alice: AI Score not available yet")
        else:
            print(f"   Alice: Post creation failed: {post_response.status_code}")
    else:
        print(f"   Alice: Photo upload failed: {upload_response.status_code}")
    
    print("\n3. Testing Feed...")
    feed_response = client.get('/api/feed/')
    if feed_response.status_code == 200:
        posts = feed_response.data
        print(f"   Feed: {len(posts)} posts found")
        
        for post in posts[:2]:  # Afficher les 2 premiers posts
            print(f"   - Post by {post.get('author', 'Unknown')}: {post.get('caption', 'No caption')[:50]}...")
            if post.get('ai_score'):
                print(f"     AI Score: {post['ai_score'].get('score', 0)}/100")
            print(f"     Likes: {post.get('likes_count', 0)}")
    else:
        print(f"   Feed error: {feed_response.status_code}")
    
    print("\n4. Testing Social Interactions...")
    # Bob like le post d'Alice
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens["bob"]}')
    
    if posts:
        alice_post = posts[0]  # Prendre le premier post
        like_response = client.post(f'/api/posts/{alice_post["id"]}/like/', {}, format='json')
        if like_response.status_code == 200:
            print("   Bob: Liked Alice's post")
        else:
            print(f"   Bob: Like failed: {like_response.status_code}")
        
        # Bob commente le post d'Alice
        comment_data = {'text': 'Super style Alice ! 👗'}
        comment_response = client.post(f'/api/posts/{alice_post["id"]}/comment/', comment_data, format='json')
        if comment_response.status_code == 200:
            print("   Bob: Commented on Alice's post")
        else:
            print(f"   Bob: Comment failed: {comment_response.status_code}")
    
    print("\n5. Testing Follow System...")
    # Bob suit Alice
    follow_response = client.post('/api/users/alice/follow/', {}, format='json')
    if follow_response.status_code == 200:
        print("   Bob: Now following Alice")
    else:
        print(f"   Bob: Follow failed: {follow_response.status_code}")
    
    print("\n✅ SOCIAL MEDIA FLOW TEST COMPLETE!")
    print("\n📋 Ready for frontend testing:")
    print("   1. Login with alice/bob")
    print("   2. Upload photo with caption")
    print("   3. See AI score in feed")
    print("   4. Like/comment posts")
    print("   5. Follow other users")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
