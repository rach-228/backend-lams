from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone

from .models import (
    EmailOTP,
    Profile, Post, Like, Follow,
    Photo, Evaluation, ScoreDetails, History, Comment
)

User = get_user_model()


# ============================
#  USER
# ============================

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]


class RegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username", "first_name", "last_name",
            "email", "password", "password2"
        ]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        validate_password(data["password"])
        
        # Vérifier si le username existe déjà
        if User.objects.filter(username=data["username"]).exists():
            raise serializers.ValidationError("Username already exists")
        
        # Vérifier si l'email existe déjà
        if User.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError("Email already exists")
            
        return data

    def create(self, validated_data):
        validated_data.pop("password2")
        return User.objects.create_user(**validated_data)


# ============================
#  PROFILE
# ============================

class ProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)  # ID de l'utilisateur
    id = serializers.IntegerField(read_only=True)  # ID du profile
    username = serializers.CharField(source="user.username", read_only=True)
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    total_likes = serializers.SerializerMethodField()
    posts = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()  # Changer pour utiliser SerializerMethodField

    class Meta:
        model = Profile
        fields = [
            "user_id",  # ID de l'utilisateur pour l'API
            "id",  # ID du profile
            "username",
            "bio",
            "avatar",
            "followers_count",
            "following_count",
            "total_likes",
            "posts",
        ]

    def get_avatar(self, obj):
        if obj.avatar:
            request = self.context.get("request")
            from django.conf import settings
            if request:
                # Normaliser le chemin pour utiliser des forward slashes
                avatar_path = obj.avatar.name.replace('\\', '/') if hasattr(obj.avatar, 'name') else str(obj.avatar).replace('\\', '/')
                return f"{request.scheme}://{request.get_host()}{settings.MEDIA_URL}{avatar_path}"
            return str(obj.avatar)
        return None

    def get_followers_count(self, obj):
        return Follow.objects.filter(followee=obj.user).count()

    def get_following_count(self, obj):
        return Follow.objects.filter(follower=obj.user).count()

    def get_total_likes(self, obj):
        return Like.objects.filter(post__author=obj.user).count()

    def get_posts(self, obj):
        posts = Post.objects.filter(author=obj.user).order_by("-created_at")
        request = self.context.get("request")
        return PostSerializer(posts, many=True, context={"request": request}).data


# ============================
#  POSTS
# ============================

class PostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    author_id = serializers.IntegerField(source="author.id", read_only=True)
    likes_count = serializers.SerializerMethodField()
    photo_detail = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    ai_score = serializers.SerializerMethodField()
    comments = serializers.SerializerMethodField()
    author_avatar = serializers.SerializerMethodField()
    shares_count = serializers.SerializerMethodField()
    saves_count = serializers.SerializerMethodField()
    is_shared = serializers.SerializerMethodField()
    is_saved = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "author",
            "author_id",
            "author_avatar",
            "photo",
            "photo_detail",
            "caption",
            "created_at",
            "likes_count",
            "is_liked",
            "shares_count",
            "is_shared",
            "saves_count",
            "is_saved",
            "ai_score",
            "comments",
        ]

    def get_likes_count(self, obj):
        # Compter les likes pour ce post
        likes = Like.objects.filter(post=obj)
        count = likes.count()
        return count

    def get_photo_detail(self, obj):
        if obj.photo:
            request = self.context.get("request")
            from django.conf import settings
            
            # Normaliser le chemin pour utiliser des forward slashes
            photo_path = obj.photo.name.replace('\\', '/') if hasattr(obj.photo, 'name') else str(obj.photo).replace('\\', '/')
            
            if request:
                return {
                    "id": obj.photo.id,
                    "image": f"{request.scheme}://{request.get_host()}{settings.MEDIA_URL}{photo_path}"
                }
            return {
                "id": obj.photo.id,
                "image": str(obj.photo)
            }
        return None

    def get_is_liked(self, obj):
        # Vérifier si l'utilisateur actuel a liké
        request = self.context.get("request")
        
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            user_like = Like.objects.filter(post=obj, user=request.user)
            is_liked = user_like.exists()
            return is_liked
        
        return False

    def get_shares_count(self, obj):
        # Compter les partages (si modèle Share existe)
        try:
            from api.models import Share
            return Share.objects.filter(post=obj).count()
        except ImportError:
            return 0

    def get_is_shared(self, obj):
        # Vérifier si l'utilisateur actuel a partagé
        request = self.context.get("request")
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            try:
                from api.models import Share
                return Share.objects.filter(post=obj, user=request.user).exists()
            except ImportError:
                return False
        return False

    def get_saves_count(self, obj):
        # Compter les enregistrements (si modèle Save existe)
        try:
            from api.models import Save
            return Save.objects.filter(post=obj).count()
        except ImportError:
            return 0

    def get_is_saved(self, obj):
        # Vérifier si l'utilisateur actuel a enregistré
        request = self.context.get("request")
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            try:
                from api.models import Save
                return Save.objects.filter(post=obj, user=request.user).exists()
            except ImportError:
                return False
        return False

    def get_ai_score(self, obj):
        try:
            # Accéder à l'évaluation via la photo
            if obj.photo and hasattr(obj.photo, 'evaluation'):
                evaluation = obj.photo.evaluation
                return {
                    "score": evaluation.final_score,
                    "style": evaluation.detected_style
                }
        except (Evaluation.DoesNotExist, AttributeError):
            pass
        return None

    def get_comments(self, obj):
        # Récupère TOUS les commentaires du post avec détails complets
        comments = Comment.objects.filter(post=obj).order_by('created_at')
        
        comments_list = []
        for comment in comments:
            comments_list.append({
                "id": comment.id,
                "author": comment.user.username,
                "author_id": comment.user.id,
                "author_avatar": self.get_comment_author_avatar(comment.user),
                "is_mentor": self.get_author_mentor_status(comment.user),  
                "followers_count": self.get_author_followers_count(comment.user),
                "content": comment.content,
                "created_at": comment.created_at.isoformat()
            })
        
        return comments_list
    
    def get_author_followers_count(self, user):
        """Récupère le nombre de followers de l'auteur"""
        try:
            profile = user.profile
            followers_count = profile.followers_count or 0
            return followers_count
        except (Profile.DoesNotExist, AttributeError):
            return 0

    def get_comment_author_avatar(self, user):
        """Récupère l'avatar de l'auteur du commentaire"""
        try:
            profile = user.profile
            if profile.avatar:
                request = self.context.get("request")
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
            print(f"DEBUG MENTOR: {user.username} - followers: {followers_count} - is_mentor: {is_mentor}")
            return is_mentor
        except (Profile.DoesNotExist, AttributeError):
            print(f"DEBUG MENTOR: {user.username} - PAS DE PROFILE")
            return False

    def get_author_avatar(self, obj):
        try:
            profile = obj.author.profile
            if profile.avatar:
                request = self.context.get("request")
                from django.conf import settings
                if request and hasattr(request, 'scheme'):
                    # Normaliser le chemin pour utiliser des forward slashes
                    avatar_path = profile.avatar.name.replace('\\', '/') if hasattr(profile.avatar, 'name') else str(profile.avatar).replace('\\', '/')
                    return f"{request.scheme}://{request.get_host()}{settings.MEDIA_URL}{avatar_path}"
                return str(profile.avatar)
        except Profile.DoesNotExist:
            return None
        return None


class CreatePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ["photo", "caption"]


# ============================
#  OTP
# ============================

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)

    def validate(self, data):
        user = User.objects.get(email=data["email"])
        otp = EmailOTP.objects.filter(
            user=user,
            code=data["code"],
            is_used=False
        ).last()

        if not otp or otp.expires_at < timezone.now():
            raise serializers.ValidationError("OTP invalide")

        otp.is_used = True
        otp.save()

        refresh = RefreshToken.for_user(user)

        return {
            "user": UserSerializer(user).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }


# ============================
#  PHOTO
# ============================

class PhotoSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Photo
        fields = ["id", "image_path", "uploaded_at", "image_url"]
        read_only_fields = ["id", "uploaded_at"]

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image_path and request:
            from django.conf import settings
            if not obj.image_path.startswith('http'):
                return request.build_absolute_uri(f"{settings.MEDIA_URL}{obj.image_path}")
            return obj.image_path
        return obj.image_path


# ============================
#  EVALUATION
# ============================

class ScoreDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreDetails
        fields = [
            "style_score", "harmony_score", "coherence_score",
            "cleanliness_score", "posture_score", "accessories_score",
            "elegance_score"
        ]


class EvaluationSerializer(serializers.ModelSerializer):
    score_details = ScoreDetailsSerializer(read_only=True)
    photo = PhotoSerializer(read_only=True)

    class Meta:
        model = Evaluation
        fields = [
            "id", "photo", "final_score", "created_at",
            "score_details", "detected_style"
        ]
        read_only_fields = ["id", "created_at"]


# ============================
#  HISTORY
# ============================

class HistorySerializer(serializers.ModelSerializer):
    photo = PhotoSerializer(read_only=True)
    evaluation = EvaluationSerializer(read_only=True)

    class Meta:
        model = History
        fields = ["id", "photo", "evaluation", "created_at"]
        read_only_fields = ["id", "created_at"]
