import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from api.models import Post, Like, User

print("=== VÉRIFICATION DES LIKES ===")
print()

# Vérifier tous les likes
print("❤️ TOUS LES LIKES:")
likes = Like.objects.all().order_by('-created_at')
if likes.exists():
    for like in likes:
        print(f"Like {like.id}:")
        print(f"  Post: {like.post.id} (par {like.post.author.username})")
        print(f"  Utilisateur: {like.user.username} (ID: {like.user.id})")
        print(f"  Date: {like.created_at}")
        print()
else:
    print("❌ AUCUN LIKE TROUVÉ")

print()
print("📊 POSTS AVEC LIKES:")
posts_with_likes = Post.objects.filter(like__isnull=False).distinct()
if posts_with_likes.exists():
    for post in posts_with_likes:
        like_count = Like.objects.filter(post=post).count()
        print(f"Post {post.id} ({post.author.username}): {like_count} like(s)")
        # Afficher les utilisateurs qui ont liké
        post_likes = Like.objects.filter(post=post)
        for like in post_likes:
            print(f"  - Liké par: {like.user.username}")
        print()
else:
    print("❌ AUCUN POST AVEC LIKES")

print()
print("👤 UTILISATEURS ACTIFS (LIKES):")
users = User.objects.all()
for user in users:
    user_likes = Like.objects.filter(user=user).count()
    if user_likes > 0:
        print(f"{user.username}: {user_likes} like(s)")

print()
print("🔍 VÉRIFICATION SPÉCIFIQUE DU POST 13:")
post_13 = Post.objects.get(id=13)
post_13_likes = Like.objects.filter(post=post_13)
print(f"Post 13 ({post_13.author.username}): {post_13_likes.count()} like(s)")
for like in post_13_likes:
    print(f"  - Liké par: {like.user.username} à {like.created_at}")

print()
print("=== FIN VÉRIFICATION ===")
