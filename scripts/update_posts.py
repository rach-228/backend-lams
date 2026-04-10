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

print("=== MISE À JOUR DES POSTS ===")
print()

# Mettre à jour tous les posts avec des valeurs de test
posts = Post.objects.all()
count = 0

for post in posts:
    # Donner des likes aléatoires entre 0 et 10
    if post.likes_count == 0:
        post.likes_count = count % 5 + 1  # 1 à 5 likes
        count += 1
    
    # Donner un score AI aléatoire entre 70 et 95
    if post.ai_score is None:
        post.ai_score = 70 + (count % 26)  # 70 à 95
        count += 1
    
    post.save()
    print(f'Post {post.id} - User: {post.author.username} - Likes: {post.likes_count} - Score: {post.ai_score}')

print()
print(f'{count} posts mis à jour !')
print()
print("=== VÉRIFICATION DES COMPTEURS ===")
print()

# Vérifier les compteurs par utilisateur
users = User.objects.all()
for user in users:
    posts_count = Post.objects.filter(author=user).count()
    total_likes = Post.objects.filter(author=user).aggregate(total=models.Sum('likes_count'))['total'] or 0
    valid_styles = Post.objects.filter(author=user, ai_score__gt=80).count()
    
    print(f'User: {user.username}')
    print(f'  Posts: {posts_count}')
    print(f'  Total Likes: {total_likes}')
    print(f'  Styles >80: {valid_styles}')
    print(f'  Mentor Status: {valid_styles >= 1 and posts_count >= 1 and total_likes >= 1}')
    print('-' * 30)
