from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
import random
import os

from .models import User, EmailOTP, Profile, Post, Like, Follow, Photo, Evaluation, ScoreDetails, History, Comment
from .serializers import (
    RegisterSerializer, UserSerializer,
    ProfileSerializer, PostSerializer, CreatePostSerializer,
    PhotoSerializer, EvaluationSerializer, HistorySerializer
)
from .ai.yolo.yolo_detector import YOLODetector
from .ai.scoring import compute_scores
# from .ai.style_engine.engine import StyleEngine  # Commenté pour éviter l'erreur cv2


# ============================
#  REGISTER
# ============================

class RegisterView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Créer le profile avec les valeurs par défaut requises
        Profile.objects.create(
            user=user,
            is_mentor=False,  # Valeur par défaut
            total_points=0,    # Valeur par défaut
            followers_count=0  # Valeur par défaut
        )

        return Response(UserSerializer(user).data, status=201)


# ============================
#  LOGIN + OTP
# ============================

class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        user = authenticate(
            username=request.data.get("username"),
            password=request.data.get("password")
        )

        if not user:
            return Response({"error": "Invalid credentials"}, status=401)

        # 📧 ENVOI DU CODE 2FA PAR EMAIL
        code = str(random.randint(100000, 999999))
        EmailOTP.objects.create(
            user=user,
            code=code,
            expires_at=timezone.now() + timedelta(minutes=10)
        )

        # 📧 ENVOYER L'EMAIL VRAIMENT
        from django.core.mail import send_mail
        from django.conf import settings
        try:
            send_mail(
                subject="Votre code de vérification (2FA) - Look At My Style",
                message=f"Bonjour {user.first_name},\n\nVotre code de connexion est : {code}\nIl expire dans 10 minutes.\n\nCordialement,\nL'équipe Look At My Style",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False
            )
            email_sent = True
        except Exception as e:
            print(f"Error sending email: {e}")
            email_sent = False

        # 🎯 RETOURNER SEULEMENT LA CONFIRMATION D'ENVOI D'EMAIL
        return Response({
            "user_id": user.id,
            "email_sent": email_sent,  # Pour savoir si l'email a été envoyé
            "email": user.email,  # Pour confirmation
            "expires_at": timezone.now() + timedelta(minutes=10)  # Pour info
        })


class VerifyOTPView(APIView):
    permission_classes = []

    def post(self, request):
        user_id = request.data.get("user_id")
        code = request.data.get("code")

        otp = EmailOTP.objects.filter(
            user_id=user_id,
            code=code,
            is_used=False,
            expires_at__gt=timezone.now()
        ).first()

        if not otp:
            return Response({"error": "Invalid OTP"}, status=400)

        otp.is_used = True
        otp.save()

        refresh = RefreshToken.for_user(otp.user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(otp.user).data
        })


# ============================
#  PROFILE (CONNECTED USER)
# ============================

class MyProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, created = Profile.objects.get_or_create(
            user=request.user,
            defaults={
                'is_mentor': False,
                'total_points': 0,
                'followers_count': 0
            }
        )
        return Response(ProfileSerializer(profile, context={"request": request}).data)


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            profile, created = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'is_mentor': False,
                    'total_points': 0,
                    'followers_count': 0
                }
            )
            
            return Response(ProfileSerializer(profile, context={"request": request}).data)
            
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)


# ============================
#  POSTS / FEED
# ============================

class CreatePostView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Handle photo ID or photo object
        photo_id = request.data.get('photo')
        if photo_id:
            try:
                photo = Photo.objects.get(id=photo_id, user=request.user)
            except Photo.DoesNotExist:
                return Response({"error": "Photo not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            photo = None

        serializer = CreatePostSerializer(data={
            'photo': photo.id if photo else None,
            'caption': request.data.get('caption', '')
        })
        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)
        
        # 🎯 DÉCLENCHER L'ÉVALUATION IA AUTOMATIQUEMENT (si disponible)
        try:
            print("=== DÉBUT ANALYSE YOLO ===")
            print(f"Post ID: {post.id}")
            print(f"Photo ID: {photo.id}")
            print(f"Photo path: {photo.image_path}")
            
            # Importer le système d'évaluation complet
            from api.ai.evaluate_style import evaluate_image_style
            
            # Obtenir le chemin complet de l'image
            from django.conf import settings
            image_path = os.path.join(settings.MEDIA_ROOT, photo.image_path)
            print(f"Image path complet: {image_path}")
            
            # Vérifier si le fichier existe
            if not os.path.exists(image_path):
                print(f"ERREUR: Fichier image non trouvé: {image_path}")
                raise FileNotFoundError(f"Image non trouvée: {image_path}")
            
            print("Lancement de l'analyse YOLO...")
            # Évaluer l'image avec le système complet
            ai_result = evaluate_image_style(image_path)
            print(f"Résultat YOLO brut: {ai_result}")
            
            if ai_result and ai_result.get('success'):
                # Créer l'évaluation avec les scores complets
                from django.db import connection
                with connection.cursor() as cursor:
                    cursor.execute(
                        'INSERT INTO api_evaluation (photo_id, final_score, detected_style, created_at) VALUES (%s, %s, %s, NOW())',
                        [photo.id, ai_result.get('final_score', 0), ai_result.get('detected_style', 'Unknown')]
                    )
                    
                    # Récupérer l'ID de l'évaluation créée
                    cursor.execute('SELECT id FROM api_evaluation WHERE photo_id = %s ORDER BY created_at DESC LIMIT 1', [photo.id])
                    evaluation_id = cursor.fetchone()[0]
                
                # Créer les détails du score
                ScoreDetails.objects.create(
                    evaluation_id=evaluation_id,
                    style_score=ai_result.get('style_score', 0),
                    harmony_score=ai_result.get('harmony_score', 0),
                    coherence_score=ai_result.get('coherence_score', 0),
                    cleanliness_score=ai_result.get('cleanliness_score', 0),
                    posture_score=ai_result.get('posture_score', 0),
                    accessories_score=ai_result.get('accessories_score', 0),
                    elegance_score=ai_result.get('elegance_score', 0),
                    bonus_color_assort=ai_result.get('bonus_color_assort', 0),
                    bonus_harmony=ai_result.get('bonus_harmony', 0),
                    malus_incoherence=ai_result.get('malus_incoherence', 0)
                )
                
                print(f"IA Evaluation completed for post {post.id}: {ai_result.get('final_score', 0)}/100 ({ai_result.get('detected_style', 'Unknown')})")
            else:
                print(f"IA Evaluation failed for post {post.id}: {ai_result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"Error during IA evaluation for post {post.id}: {e}")
        
        # 🎯 TOUJOURS créer une évaluation par défaut (même si IA échoue)
        try:
            # Vérifier si une évaluation existe déjà
            if not Evaluation.objects.filter(photo=photo).exists():
                # Utiliser SQL direct pour contourner le problème de champ
                from django.db import connection
                with connection.cursor() as cursor:
                    cursor.execute(
                        'INSERT INTO api_evaluation (photo_id, final_score, created_at) VALUES (%s, %s, NOW())',
                        [photo.id, 0]  # Score 0 si pas de détection
                    )
                print(f"Default evaluation created for post {post.id}")
        except Exception as fallback_error:
            print(f"Could not create default evaluation: {fallback_error}")
        
        # Recharger le post pour s'assurer que l'évaluation IA est incluse
        post.refresh_from_db()
        return Response(PostSerializer(post, context={"request": request}).data, status=201)


class FeedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # DEBUG API FEED - Données brutes de la base
        print("=== DEBUG API FEED ===")
        print(f"Utilisateur connecté: {request.user.username} (ID: {request.user.id})")
        
        # Feed : posts de TOUS les utilisateurs SAUF soi-même (logique TikTok)
        posts = Post.objects.exclude(author=request.user).order_by("-created_at")
        print(f"Nombre de posts trouvés: {posts.count()}")
        
        # DEBUG chaque post
        for i, post in enumerate(posts):
            print(f"\n--- Post {i+1} ---")
            print(f"ID: {post.id}")
            print(f"Auteur: {post.author.username} (ID: {post.author.id})")
            print(f"Caption: {post.caption}")
            print(f"Photo: {post.photo}")
            print(f"Photo ID: {post.photo.id if post.photo else 'None'}")
            print(f"Photo name: {post.photo.name if post.photo and hasattr(post.photo, 'name') else 'None'}")
            print(f"Created: {post.created_at}")
            
            # DEBUG Evaluation YOLO
            if hasattr(post, 'evaluation') and post.evaluation:
                eval_obj = post.evaluation
                print(f"Évaluation ID: {eval_obj.id}")
                print(f"Score final: {eval_obj.final_score}")
                print(f"Style détecté: {eval_obj.detected_style}")
                if hasattr(eval_obj, 'score_details'):
                    print(f"Détails score: {eval_obj.score_details}")
            else:
                print("PAS D'ÉVALUATION YOLO")
        
        # FORCER le contexte avec l'utilisateur connecté
        serializer = PostSerializer(posts, many=True, context={"request": request})
        
        # DEBUG Serializer output
        print(f"\n=== SERIALIZER OUTPUT ===")
        for i, post_data in enumerate(serializer.data):
            print(f"\nPost {i+1} sérialisé:")
            print(f"  ID: {post_data.get('id')}")
            print(f"  Author: {post_data.get('author')}")
            print(f"  Caption: {post_data.get('caption')}")
            print(f"  Photo: {post_data.get('photo')}")
            print(f"  AI Score: {post_data.get('ai_score')}")
        
        print("=== FIN DEBUG API FEED ===\n")
        
        return Response(serializer.data)


# ============================
#  FOLLOW
# ============================

class ToggleFollowView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        target = User.objects.get(id=user_id)

        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            followee=target
        )

        if not created:
            follow.delete()
            return Response({"following": False})

        return Response({"following": True})


class FollowUserView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
            
            # Vérifier si l'utilisateur ne suit pas déjà
            if Follow.objects.filter(follower=request.user, followee=target).exists():
                return Response({"error": "You already follow this user"}, status=400)
            
            # Créer le follow
            Follow.objects.create(follower=request.user, followee=target)
            
            return Response({
                "success": True,
                "message": f"You are now following {target.username}",
                "followers_count": Follow.objects.filter(followee=target).count()
            })
            
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)


class UnfollowUserView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
            
            # Vérifier si l'utilisateur suit déjà
            follow = Follow.objects.filter(follower=request.user, followee=target).first()
            if not follow:
                return Response({"error": "You don't follow this user"}, status=400)
            
            # Supprimer le follow
            follow.delete()
            
            return Response({
                "success": True,
                "message": f"You unfollowed {target.username}",
                "followers_count": Follow.objects.filter(followee=target).count()
            })
            
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)


class UpdateProfilePhotoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Récupérer la photo de profil actuelle"""
        try:
            profile = request.user.profile
            if profile.avatar:
                return Response({
                    "avatar_url": profile.avatar.url,
                    "has_avatar": True
                })
            else:
                return Response({
                    "avatar_url": None,
                    "has_avatar": False
                })
        except Profile.DoesNotExist:
            # Créer un profil s'il n'existe pas
            Profile.objects.create(user=request.user)
            return Response({
                "avatar_url": None,
                "has_avatar": False
            })

    def post(self, request):
        """Mettre à jour la photo de profil"""
        try:
            profile = request.user.profile
            
            if 'avatar' not in request.FILES:
                return Response({"error": "Aucune photo fournie"}, status=400)
            
            # Supprimer l'ancienne photo si elle existe
            if profile.avatar:
                profile.avatar.delete()
            
            # Sauvegarder la nouvelle photo
            profile.avatar = request.FILES['avatar']
            profile.save()
            
            return Response({
                "success": True,
                "message": "Photo de profil mise à jour avec succès",
                "avatar_url": profile.avatar.url
            })
            
        except Profile.DoesNotExist:
            # Créer un profil s'il n'existe pas
            profile = Profile.objects.create(user=request.user)
            
            if 'avatar' in request.FILES:
                profile.avatar = request.FILES['avatar']
                profile.save()
                
                return Response({
                    "success": True,
                    "message": "Photo de profil créée avec succès",
                    "avatar_url": profile.avatar.url
                })
            else:
                return Response({"error": "Aucune photo fournie"}, status=400)
                
        except Exception as e:
            return Response({"error": str(e)}, status=500)


class FollowStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
            
            # Vérifier si l'utilisateur suit la cible
            is_following = Follow.objects.filter(follower=request.user, followee=target).exists()
            
            # Compter les followers et following
            followers_count = Follow.objects.filter(followee=target).count()
            following_count = Follow.objects.filter(follower=target).count()
            
            return Response({
                "is_following": is_following,
                "followers_count": followers_count,
                "following_count": following_count,
                "user_id": user_id,
                "username": target.username
            })
            
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)


# ============================
#  PHOTO UPLOAD
# ============================

class PhotoUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if 'photo' not in request.FILES:
            return Response({"error": "No photo provided"}, status=status.HTTP_400_BAD_REQUEST)

        photo_file = request.FILES['photo']
        
        # Save the photo using Django's file handling
        from django.conf import settings
        import uuid
        
        # Generate unique filename
        file_ext = os.path.splitext(photo_file.name)[1]
        filename = f"{uuid.uuid4()}{file_ext}"
        
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'photos')
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, filename)
        with open(file_path, 'wb+') as destination:
            for chunk in photo_file.chunks():
                destination.write(chunk)

        # Store relative path for database
        relative_path = os.path.join('photos', filename)

        # Create Photo object
        photo = Photo.objects.create(
            user=request.user,
            image_path=relative_path
        )

        serializer = PhotoSerializer(photo, context={"request": request})
        return Response({"id": photo.id, "photo": serializer.data.get("image_url", relative_path)}, status=status.HTTP_201_CREATED)


# ============================
#  EVALUATION
# ============================

class CreateEvaluationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        photo_id = request.data.get('photo')
        if not photo_id:
            return Response({"error": "Photo ID required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            photo = Photo.objects.get(id=photo_id, user=request.user)
        except Photo.DoesNotExist:
            return Response({"error": "Photo not found"}, status=status.HTTP_404_NOT_FOUND)

        # Get full image path
        from django.conf import settings
        image_path = os.path.join(settings.MEDIA_ROOT, photo.image_path)

        # Run YOLO detection
        detector = YOLODetector()
        yolo_detections = detector.detect(image_path)
        
        # Extract classes and accessories
        detected_classes = [d["class"] for d in yolo_detections]
        accessories = [d["class"] for d in yolo_detections if d["class"] in ["watch", "chain", "hat", "cap", "sunglasses"]]
        clothing_items = [d["class"] for d in yolo_detections if d["class"] not in accessories]

        # Use StyleEngine to detect style and extract colors
        style_engine = StyleEngine(yolo_detections)
        style_profile, _ = style_engine.detect_style_profile()
        
        # Extract colors from image
        from .ai.style_engine.colors.engine import analyze_colors
        color_data = analyze_colors(image_path)
        clothing_colors = [str(c) for c in color_data.get("dominant_colors", [])]
        accessory_colors = []  # Can be enhanced later

        # Compute scores using the scoring module
        score_data = compute_scores(
            detections=detected_classes,
            accessories=accessories,
            clothing_colors=clothing_colors,
            accessory_colors=accessory_colors,
            detected_style=style_profile,
            posture_quality="good",  # Default, could be improved
            cleanliness="good"  # Default, could be improved
        )

        # Create Evaluation with detected_style
        evaluation = Evaluation.objects.create(
            photo=photo,
            final_score=score_data["final_score"],
            detected_style=style_profile
        )

        # Create ScoreDetails
        ScoreDetails.objects.create(
            evaluation=evaluation,
            style_score=score_data["style_score"],
            harmony_score=score_data["harmony_score"],
            coherence_score=score_data["coherence_score"],
            cleanliness_score=score_data["cleanliness_score"],
            posture_score=score_data["posture_score"],
            accessories_score=score_data["accessories_score"],
            elegance_score=score_data["elegance_score"]
        )

        # Create History entry
        History.objects.create(
            user=request.user,
            photo=photo,
            evaluation=evaluation
        )

        serializer = EvaluationSerializer(evaluation, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EvaluationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, eval_id):
        try:
            evaluation = Evaluation.objects.get(id=eval_id)
            # Check if user owns the photo
            if evaluation.photo.user != request.user:
                return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)
        except Evaluation.DoesNotExist:
            return Response({"error": "Evaluation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = EvaluationSerializer(evaluation, context={"request": request})
        return Response(serializer.data)


# ============================
#  HISTORY
# ============================

class HistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = History.objects.filter(user=request.user).order_by("-created_at")
        serializer = HistorySerializer(history, many=True, context={"request": request})
        return Response(serializer.data)


# ============================
#  LIKES
# ============================

class ToggleLikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post
        )

        if not created:
            like.delete()
            is_liked = False
        else:
            is_liked = True

        # Compter les likes réels
        likes_count = Like.objects.filter(post=post).count()
        
        # METTRE À JOUR le champ likes_count du post
        post.likes_count = likes_count
        post.save(update_fields=['likes_count'])

        return Response({
            "success": True,
            "is_liked": is_liked,
            "likes_count": likes_count
        })


# ============================
#  COMMENTS (Optional - can be added later)
# ============================

class CreateCommentView(APIView):
    permission_classes = [IsAuthenticated]

    def get_comment_author_avatar(self, user):
        """Récupère l'avatar de l'auteur du commentaire"""
        try:
            profile = user.profile
            if profile.avatar:
                request = getattr(self, 'request', None)
                if request:
                    return request.build_absolute_uri(profile.avatar.url)
                return profile.avatar.url
        except (Profile.DoesNotExist, AttributeError):
            pass
        return None
    
    def get_author_mentor_status(self, user):
        """Vérifie si l'auteur du commentaire est un mentor - UTILISE followers_count COMME PROFILEPAGE"""
        try:
            profile = user.profile
            # Utiliser followers_count comme ProfilePage: followers_count >= 1
            followers_count = profile.followers_count or 0
            is_mentor = followers_count >= 1
            print(f"DEBUG MENTOR VIEW: {user.username} - followers: {followers_count} - is_mentor: {is_mentor}")
            return is_mentor
        except (Profile.DoesNotExist, AttributeError):
            print(f"DEBUG MENTOR VIEW: {user.username} - PAS DE PROFILE")
            return False

    def get_author_followers_count(self, user):
        """Récupère le nombre de followers de l'auteur - MÊME LOGIQUE QUE PROFILEPAGE"""
        try:
            profile = user.profile
            return profile.followers_count or 0
        except (Profile.DoesNotExist, AttributeError):
            return 0

    def post(self, request, post_id):
        try:
            print(f"CreateCommentView: Début pour post_id={post_id}")
            
            # Récupérer le post
            post = Post.objects.get(id=post_id)
            print(f"Post trouvé: {post}")
            
            # Récupérer le contenu
            content = request.data.get('content', '').strip()
            print(f"Content: '{content}'")
            
            if not content:
                return Response({"error": "Content cannot be empty"}, status=400)
            
            # Créer le commentaire
            comment = Comment.objects.create(
                user=request.user,
                post=post,
                content=content  # Utiliser le champ 'content'
            )
            print(f"Commentaire créé: {comment.id}")
            
            return Response({
                "success": True,
                "comment": {
                    "id": comment.id,
                    "author": request.user.username,
                    "author_id": request.user.id,
                    "author_avatar": self.get_comment_author_avatar(request.user),
                    "is_mentor": self.get_author_mentor_status(request.user),  # Ajout statut mentor
                    "followers_count": self.get_author_followers_count(request.user),  # AJOUT
                    "content": comment.content,
                    "created_at": comment.created_at.isoformat()
                }
            })
            
        except Post.DoesNotExist:
            print(f"Post {post_id} non trouvé")
            return Response({"error": "Post not found"}, status=404)
        except Exception as e:
            print(f"Erreur inattendue: {e}")
            return Response({"error": str(e)}, status=500)
