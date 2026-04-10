#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User, Photo, Post, Evaluation, Profile
from django.conf import settings

print("ANALYSE DE LA BASE DE DONNÉES")
print("=" * 50)

# 1. Utilisateurs
print("\nUTILISATEURS:")
users = User.objects.all()
for user in users:
    print(f"  - {user.username} (ID: {user.id})")

# 2. Photos uploadées
print("\nPHOTOS UPLOADÉES:")
photos = Photo.objects.all().order_by('-uploaded_at')
for photo in photos:
    print(f"  - Photo {photo.id}: {photo.user.username} -> {photo.image_path}")
    print(f"    Uploadé: {photo.uploaded_at}")

# 3. Posts créés
print("\nPOSTS CRÉÉS:")
posts = Post.objects.all().order_by('-created_at')
for post in posts:
    print(f"  - Post {post.id}: {post.author.username}")
    print(f"    Photo: {post.photo.id if post.photo else 'None'}")
    print(f"    Caption: {post.caption[:50]}..." if len(post.caption) > 50 else f"    Caption: {post.caption}")
    print(f"    Créé: {post.created_at}")

# 4. Évaluations IA
print("\nEVALUATIONS IA:")
evaluations = Evaluation.objects.all().order_by('-created_at')
for eval in evaluations:
    print(f"  - Évaluation {eval.id}: Photo {eval.photo.id}")
    print(f"    Score: {eval.final_score}/100")
    print(f"    Style: {eval.detected_style or 'Non défini'}")

# 5. Profils
print("\nPROFILS:")
profiles = Profile.objects.all()
for profile in profiles:
    print(f"  - Profil {profile.user.username}")
    print(f"    Bio: {profile.bio[:30]}..." if len(profile.bio) > 30 else f"    Bio: {profile.bio}")
    print(f"    Points: {profile.total_points}")

# 6. Structure des dossiers media
print("\nSTRUCTURE MEDIA:")
media_root = settings.MEDIA_ROOT
print(f"  Media Root: {media_root}")
if os.path.exists(media_root):
    photos_dir = os.path.join(media_root, 'photos')
    if os.path.exists(photos_dir):
        photo_files = os.listdir(photos_dir)
        print(f"  Photos dans media/photos/: {len(photo_files)} fichiers")
        for file in photo_files[-5:]:  # Derniers 5 fichiers
            print(f"    - {file}")
    else:
        print("  Dossier photos/ n'existe pas")
else:
    print("  Dossier media n'existe pas")

# 7. Relations User → Posts
print("\nRELATIONS USER → POSTS:")
for user in users:
    user_posts = Post.objects.filter(author=user)
    print(f"  {user.username}: {user_posts.count()} posts")
    for post in user_posts:
        print(f"    - Post {post.id} (Photo: {post.photo.id if post.photo else 'None'})")

# 8. Test du chargement du profil
print("\nTEST CHARGEMENT PROFIL:")
alice = User.objects.filter(username='alice').first()
if alice:
    alice_posts = Post.objects.filter(author=alice)
    print(f"  Alice a {alice_posts.count()} posts")
    for post in alice_posts:
        print(f"    - Post {post.id}: {post.caption[:30]}...")
        if post.photo:
            print(f"      Photo ID: {post.photo.id}")
            print(f"      Photo path: {post.photo.image_path}")
        else:
            print(f"      Pas de photo associée")

print("\n" + "=" * 50)
print("ANALYSE TERMINÉE")
