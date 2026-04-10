#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from api.models import User

# Test feed
client = APIClient()
user = User.objects.get(username='alice')
refresh = RefreshToken.for_user(user)
token = str(refresh.access_token)
client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

response = client.get('/api/feed/')
print(f'Feed status: {response.status_code}')
if response.status_code == 200:
    posts = response.data
    print(f'Posts count: {len(posts)}')
    for post in posts[:2]:
        print(f'- Post by {post.get("author", "Unknown")}: {post.get("caption", "No caption")[:30]}...')
        if post.get('ai_score'):
            print(f'  AI Score: {post["ai_score"].get("score", 0)}/100 ({post["ai_score"].get("style", "Unknown")})')
else:
    print(f'Error: {response.content.decode()}')
