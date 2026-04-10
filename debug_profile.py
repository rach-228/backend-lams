import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'style_evaluation.settings')
django.setup()

from api.models import Post, Photo, Evaluation
from api.serializers import PostSerializer
from django.contrib.auth.models import User

# Récupérer l'utilisateur kiki
user = User.objects.filter(username='kiki').first()
if user:
    # Récupérer ses posts
    posts = Post.objects.filter(author=user).order_by('-created_at')
    print(f'Posts trouvés pour {user.username}: {posts.count()}')
    
    for post in posts[:3]:
        print(f'Post {post.id}: {post.caption[:50] if post.caption else "No caption"}...')
        print(f'  Photo: {post.photo.id if post.photo else "No photo"}')
        if post.photo and hasattr(post.photo, 'evaluation'):
            print(f'  Evaluation: {post.photo.evaluation.final_score}')
            print(f'  Style: {post.photo.evaluation.detected_style}')
        else:
            print('  Evaluation: No evaluation')
        print('---')
    
    # Tester le serializer
    if posts:
        serializer = PostSerializer(posts[0])
        print('Serializer data keys:', list(serializer.data.keys()))
        print('AI score:', serializer.data.get('ai_score'))
        print('Photo detail:', serializer.data.get('photo_detail'))
else:
    print('Utilisateur kiki non trouvé')
