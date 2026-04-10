import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from api.models import Post, Photo, Evaluation

print("=== VÉRIFICATION BASE DE DONNÉES ===")
print()

# Vérifier tous les posts
print("📋 TOUS LES POSTS:")
for post in Post.objects.all().order_by('-created_at'):
    print(f"Post {post.id}:")
    print(f"  Auteur: {post.author.username} (ID: {post.author.id})")
    print(f"  Caption: '{post.caption}'")
    print(f"  Photo ID: {post.photo.id if post.photo else 'None'}")
    print(f"  Photo: {post.photo}")
    print(f"  Created: {post.created_at}")
    
    # Vérifier si la photo a une évaluation
    if post.photo and hasattr(post.photo, 'evaluation'):
        eval_obj = post.photo.evaluation
        print(f"  ✅ ÉVALUATION YOLO:")
        print(f"    Score: {eval_obj.final_score}")
        print(f"    Style: {eval_obj.detected_style}")
        if hasattr(eval_obj, 'score_details'):
            print(f"    Détails: {eval_obj.score_details}")
    else:
        print(f"  ❌ PAS D'ÉVALUATION YOLO")
    print()

print()
print("📸 TOUTES LES PHOTOS:")
for photo in Photo.objects.all():
    print(f"Photo {photo.id}: {photo}")
    if hasattr(photo, 'evaluation'):
        eval_obj = photo.evaluation
        print(f"  -> Évaluation: score={eval_obj.final_score}, style={eval_obj.detected_style}")
    else:
        print(f"  -> PAS d'évaluation")

print()
print("🤖 TOUTES LES ÉVALUATIONS:")
for eval_obj in Evaluation.objects.all():
    print(f"Évaluation {eval_obj.id}:")
    print(f"  Score: {eval_obj.final_score}")
    print(f"  Style: {eval_obj.detected_style}")
    print(f"  Photo: {eval_obj.photo}")
    print()

print("=== FIN VÉRIFICATION ===")
