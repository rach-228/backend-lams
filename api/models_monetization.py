from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()

class StyleAssistant(models.Model):
    """Assistant IA pour le style personnel"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='style_assistants')
    event_type = models.CharField(max_length=100)  # "soirée", "travail", "sport", etc.
    style_preferences = models.JSONField(default=dict)  # préférences de l'utilisateur
    conversation_history = models.JSONField(default=list)  # historique de conversation
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class ProductRecommendation(models.Model):
    """Produits recommandés par l'IA"""
    style_assistant = models.ForeignKey(StyleAssistant, on_delete=models.CASCADE, related_name='recommendations')
    product_name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    vendor_name = models.CharField(max_length=200)
    vendor_url = models.URLField()
    product_image = models.URLField()
    country_code = models.CharField(max_length=2)  # FR, US, UK, etc.
    affiliate_link = models.URLField(blank=True)  # lien d'affiliation
    created_at = models.DateTimeField(auto_now_add=True)

class MentorStatus(models.Model):
    """Statut de mentor pour les utilisateurs"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mentor_status')
    is_mentor = models.BooleanField(default=False)
    total_likes = models.PositiveIntegerField(default=0)
    valid_styles_count = models.PositiveIntegerField(default=0)
    average_style_rating = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    mentor_badge = models.CharField(max_length=50, blank=True)  # "Style Mentor", "Expert Mode"
    followers_count = models.PositiveIntegerField(default=0)
    mentor_since = models.DateTimeField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

class StyleValidation(models.Model):
    """Validation des styles par la communauté"""
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='style_validations')
    validator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='validations_made')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    comment = models.TextField(blank=True)
    is_valid = models.BooleanField(default=False)  # style considéré comme valide si rating >= 80
    created_at = models.DateTimeField(auto_now_add=True)

class PurchaseTransaction(models.Model):
    """Transactions d'achat via l'assistant"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases')
    recommendation = models.ForeignKey(ProductRecommendation, on_delete=models.CASCADE, related_name='purchases')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3)
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded')
    ], default='pending')
    commission_rate = models.DecimalField(max_digits=5, decimal_places=4, default=0.05)  # 5% commission
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

class MentorSubscription(models.Model):
    """Abonnements aux mentors"""
    mentor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentor_subscriptions')
    subscriber = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentor_subscriptions_made')
    subscription_type = models.CharField(max_length=20, choices=[
        ('free', 'Free'),
        ('premium', 'Premium'),
        ('vip', 'VIP')
    ], default='free')
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    benefits = models.JSONField(default=list)  # liste des avantages
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

# Signaux pour mettre à jour automatiquement le statut de mentor
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

@receiver(post_save, sender=StyleValidation)
def update_mentor_status_on_validation(sender, instance, created, **kwargs):
    """Met à jour le statut de mentor quand un style est validé"""
    post = instance.post
    user = post.author
    
    # Calculer les métriques
    total_likes = Post.objects.filter(author=user).aggregate(total=models.Sum('likes_count'))['total'] or 0
    valid_styles = StyleValidation.objects.filter(post__author=user, is_valid=True).count()
    avg_rating = StyleValidation.objects.filter(post__author=user, is_valid=True).aggregate(avg=models.Avg('rating'))['avg'] or 0
    followers_count = user.followers_count if hasattr(user, 'followers_count') else 0
    
    # Vérifier les conditions de mentor
    is_mentor = (
        valid_styles >= 100 and
        avg_rating >= 80 and
        total_likes >= 1000000 and
        followers_count >= 10000  # exemple de seuil
    )
    
    # Mettre à jour ou créer le statut de mentor
    mentor_status, created = MentorStatus.objects.get_or_create(user=user)
    mentor_status.total_likes = total_likes
    mentor_status.valid_styles_count = valid_styles
    mentor_status.average_style_rating = avg_rating
    mentor_status.followers_count = followers_count
    mentor_status.is_mentor = is_mentor
    
    if is_mentor and not mentor_status.mentor_since:
        mentor_status.mentor_since = timezone.now()
        mentor_status.mentor_badge = "Style Mentor"
    
    mentor_status.save()
