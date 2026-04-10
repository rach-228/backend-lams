from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings
from datetime import timedelta


# ============================
#  USER
# ============================

class User(AbstractUser):
    def __str__(self):
        return self.username


# ============================
#  PHOTO
# ============================

class Photo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image_path = models.TextField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Photo {self.id} - {self.user.username}"


# ============================
#  EVALUATION (IA)
# ============================

class Evaluation(models.Model):
    photo = models.OneToOneField(Photo, on_delete=models.CASCADE)
    final_score = models.IntegerField(default=0)
    detected_style = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ScoreDetails(models.Model):
    evaluation = models.OneToOneField(Evaluation, on_delete=models.CASCADE)

    style_score = models.IntegerField(null=True)
    harmony_score = models.IntegerField(null=True)
    coherence_score = models.IntegerField(null=True)
    cleanliness_score = models.IntegerField(null=True)
    posture_score = models.IntegerField(null=True)
    accessories_score = models.IntegerField(null=True)
    elegance_score = models.IntegerField(null=True)


# ============================
#  HISTORY
# ============================

class History(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE)
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)


# ============================
#  SOCIAL NETWORK
# ============================

class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    bio = models.TextField(blank=True, default="")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    
    # Champs requis par la base de données
    is_mentor = models.BooleanField(default=False)
    total_points = models.IntegerField(default=0)
    followers_count = models.IntegerField(default=0)

    def __str__(self):
        return self.user.username


class Post(models.Model):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posts"
    )
    photo = models.ForeignKey(
        Photo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    caption = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)
    
    # Champs manquants pour les compteurs
    likes_count = models.IntegerField(default=0)
    ai_score = models.FloatField(null=True, blank=True)  # Score AI simple
    updated_at = models.DateTimeField(auto_now=True)  # Ajout du champ manquant

    def __str__(self):
        return f"Post {self.id} by {self.author.username}"


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("user", "post")


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    content = models.TextField(default="")  # Champ principal pour le frontend
    text = models.TextField(default="", null=True, blank=True)  # Champ legacy dans la DB
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.user.username} on Post {self.post.id}"
    
    def save(self, *args, **kwargs):
        # S'assurer que les deux champs sont synchronisés
        if self.content:
            self.text = self.content
        elif self.text:
            self.content = self.text
        super().save(*args, **kwargs)


class Follow(models.Model):
    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="following"
    )
    followee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="followers"
    )

    class Meta:
        unique_together = ("follower", "followee")


# ============================
#  OTP
# ============================

class EmailOTP(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"OTP {self.code} for {self.user.username}"
