import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from api.models import Post, Comment, User

print("=== VÉRIFICATION DES COMMENTAIRES ===")
print()

# Vérifier tous les commentaires
print("📝 TOUS LES COMMENTAIRES:")
comments = Comment.objects.all().order_by('-created_at')
if comments.exists():
    for comment in comments:
        print(f"Commentaire {comment.id}:")
        print(f"  Post: {comment.post.id} (par {comment.post.author.username})")
        print(f"  Auteur: {comment.user.username} (ID: {comment.user.id})")
        print(f"  Contenu: '{comment.content}'")
        print(f"  Date: {comment.created_at}")
        print()
else:
    print("❌ AUCUN COMMENTAIRE TROUVÉ")

print()
print("📋 POSTS AVEC COMMENTAIRES:")
posts_with_comments = Post.objects.filter(comment__isnull=False).distinct()
if posts_with_comments.exists():
    for post in posts_with_comments:
        comment_count = Comment.objects.filter(post=post).count()
        print(f"Post {post.id} ({post.author.username}): {comment_count} commentaire(s)")
        # Afficher les commentaires de ce post
        post_comments = Comment.objects.filter(post=post).order_by('created_at')
        for comment in post_comments:
            print(f"  - {comment.user.username}: '{comment.content}'")
        print()
else:
    print("❌ AUCUN POST AVEC COMMENTAIRES")

print()
print("👤 UTILISATEURS ACTIFS:")
users = User.objects.all()
for user in users:
    user_comments = Comment.objects.filter(user=user).count()
    if user_comments > 0:
        print(f"{user.username}: {user_comments} commentaire(s)")

print()
print("=== FIN VÉRIFICATION ===")
