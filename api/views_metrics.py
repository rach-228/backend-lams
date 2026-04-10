from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, Avg, Sum
from .models import Post, Follow

User = get_user_model()

class ProfileMetricsView(APIView):
    """Vue pour récupérer les métriques du profil depuis la base de données"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Calculer les métriques réelles depuis la base de données"""
        user = request.user
        
        # 1. Followers count (nombre de personnes qui suivent l'utilisateur)
        followers_count = Follow.objects.filter(followee=user).count()
        
        # 2. Total likes (somme des likes_count de tous les posts)
        total_likes = Post.objects.filter(author=user).aggregate(
            total=Sum('likes_count')
        )['total'] or 0
        
        # 3. Styles validés (posts avec ai_score > 80)
        valid_styles_count = Post.objects.filter(
            author=user,
            ai_score__gt=80
        ).count()
        
        # 4. Posts count
        posts_count = Post.objects.filter(author=user).count()
        
        # 5. Following count (nombre de personnes que l'utilisateur suit)
        following_count = Follow.objects.filter(follower=user).count()
        
        # 6. Mentor Status (règle: 1 abonné + 1 post + 1 like + 1 style >80)
        is_mentor = (
            followers_count >= 1 and 
            posts_count >= 1 and 
            total_likes >= 1 and
            valid_styles_count >= 1
        )
        
        return Response({
            'followers_count': followers_count,
            'likes_count': total_likes,
            'valid_styles_count': valid_styles_count,
            'posts_count': posts_count,
            'following_count': following_count,
            'is_mentor': is_mentor,
            'mentor_rules': {
                'requirement': '1 abonné + 1 post + 1 like + 1 style >80',
                'current_status': {
                    'followers': followers_count,
                    'posts': posts_count, 
                    'likes': total_likes,
                    'styles': valid_styles_count,
                    'is_mentor': is_mentor
                }
            },
            'metrics_rules': {
                'followers': 'Compté depuis la table Follow (followee=user)',
                'likes': 'Somme des likes_count depuis tous les posts',
                'styles': 'Posts avec ai_score > 80 (styles validés)',
                'increment_rules': {
                    'followers': '+1 quand quelqu\'un suit l\'utilisateur',
                    'likes': '+1 quand un post reçoit un like',
                    'styles': '+1 quand un post obtient une note > 80'
                }
            }
        })

class UserMetricsView(APIView):
    """Vue pour récupérer les métriques d'un autre utilisateur"""
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        """Calculer les métriques pour un utilisateur spécifique"""
        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        
        # Mêmes calculs que pour le profil personnel
        followers_count = Follow.objects.filter(followee=target_user).count()
        total_likes = Post.objects.filter(author=target_user).aggregate(
            total=Sum('likes_count')
        )['total'] or 0
        valid_styles_count = Post.objects.filter(
            author=target_user,
            ai_score__gt=80
        ).count()
        posts_count = Post.objects.filter(author=target_user).count()
        following_count = Follow.objects.filter(follower=target_user).count()
        
        # 6. Mentor Status (règle: 1 abonné + 1 post + 1 like + 1 style >80)
        is_mentor = (
            followers_count >= 1 and 
            posts_count >= 1 and 
            total_likes >= 1 and
            valid_styles_count >= 1
        )
        
        return Response({
            'user_id': user_id,
            'followers_count': followers_count,
            'likes_count': total_likes,
            'valid_styles_count': valid_styles_count,
            'posts_count': posts_count,
            'following_count': following_count,
            'is_mentor': is_mentor,
            'mentor_rules': {
                'requirement': '1 abonné + 1 post + 1 like',
                'current_status': {
                    'followers': followers_count,
                    'posts': posts_count,
                    'likes': total_likes,
                    'is_mentor': is_mentor
                }
            }
        })
