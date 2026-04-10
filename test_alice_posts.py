#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User, Post, Evaluation
from api.serializers import PostSerializer

# Test du feed pour Alice
alice = User.objects.get(username='alice')
alice_posts = Post.objects.filter(author=alice).order_by('-created_at')

print(f'Alice a {alice_posts.count()} posts:')
for post in alice_posts:
    print(f'  Post {post.id}: {post.caption[:30]}...')
    if post.photo:
        print(f'    Photo: {post.photo.image_path}')
    
    # Serializer pour tester l'AI score
    serializer = PostSerializer(post)
    ai_score = serializer.data.get('ai_score')
    if ai_score:
        print(f'    AI Score: {ai_score.get("score", 0)}/100')
        print(f'    Style: {ai_score.get("style", "Unknown")}')
    else:
        print('    No AI score')
    print()
