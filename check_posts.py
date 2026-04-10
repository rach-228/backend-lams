#!/usr/bin/env python
import os
import sys
import django
from django.db import models

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'style_evaluation.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from api.models import Post, User
from django.contrib.auth import get_user_model

User = get_user_model()

print("=== VÉRIFICATION DES POSTS ===")
print()

# Vérifier tous les posts avec leurs scores
posts = Post.objects.all().select_related('author').order_by('-created_at')[:10]

for post in posts:
    score = post.ai_score.score if post.ai_score else None
    likes = post.likes_count or 0
    username = post.author.username if post.author else 'Unknown'
    
    print(f'User: {username}')
    print(f'  Caption: {post.caption[:50]}...')
    print(f'  AI Score: {score}')
    print(f'  Likes: {likes}')
    print(f'  Created: {post.created_at}')
    print('-' * 50)

print()
print("=== COMPTEURS PAR USER ===")
print()

# Compteurs par utilisateur
users = User.objects.all()
for user in users:
    posts_count = Post.objects.filter(author=user).count()
    total_likes = Post.objects.filter(author=user).aggregate(total=models.Sum('likes_count'))['total'] or 0
    valid_styles = Post.objects.filter(author=user, ai_score__score__gt=80).count()
    
    print(f'User: {user.username}')
    print(f'  Posts: {posts_count}')
    print(f'  Total Likes: {total_likes}')
    print(f'  Styles >80: {valid_styles}')
    print(f'  Mentor Status: {valid_styles >= 1 and posts_count >= 1 and total_likes >= 1}')
    print('-' * 30)
