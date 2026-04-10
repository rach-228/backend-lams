from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count, Avg, Sum
from .models_monetization import StyleAssistant, ProductRecommendation, MentorStatus, StyleValidation, PurchaseTransaction, MentorSubscription
from .models import Post
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid
import urllib.parse

User = get_user_model()

class StyleAssistantView(APIView):
    """Assistant IA pour le style personnel"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Récupérer l'historique des conversations"""
        assistants = StyleAssistant.objects.filter(user=request.user).order_by('-created_at')
        return Response({
            'assistants': [{
                'id': assistant.id,
                'event_type': assistant.event_type,
                'conversation_history': assistant.conversation_history,
                'created_at': assistant.created_at
            } for assistant in assistants]
        })

    def post(self, request):
        """Démarrer une nouvelle conversation avec l'assistant"""
        event_type = request.data.get('event_type', 'casual')
        message = request.data.get('message', '')
        country_code = request.data.get('country_code', 'FR')
        
        # Créer ou récupérer l'assistant
        assistant, created = StyleAssistant.objects.get_or_create(
            user=request.user,
            event_type=event_type,
            defaults={
                'conversation_history': [],
                'style_preferences': request.data.get('style_preferences', {})
            }
        )
        
        # Simuler la réponse de l'IA (à remplacer par un vrai appel à une IA)
        ai_response = self.generate_style_recommendation(
            message, 
            event_type, 
            assistant.style_preferences,
            country_code
        )
        
        # Ajouter à l'historique
        assistant.conversation_history.append({
            'user_message': message,
            'ai_response': ai_response,
            'timestamp': timezone.now().isoformat()
        })
        assistant.save()
        
        return Response({
            'ai_response': ai_response,
            'conversation_id': assistant.id,
            'recommendations': ai_response.get('recommendations', [])
        })

    def generate_style_recommendation(self, message, event_type, preferences, country_code):
        """Générer des recommandations de style (simulation IA)"""
        # Simulation - à remplacer par un vrai appel à GPT-4/Claude/etc.
        recommendations = []
        
        # Exemples de produits selon le pays
        products_by_country = {
            'FR': [
                {
                    'name': 'Chemise en lin élégante',
                    'price': 89.99,
                    'currency': 'EUR',
                    'vendor': 'La Redoute',
                    'url': 'https://www.laredoute.fr/chemise-lin',
                    'image': 'https://example.com/chemise-lin.jpg'
                },
                {
                    'name': 'Pantalon chino beige',
                    'price': 129.99,
                    'currency': 'EUR',
                    'vendor': 'Zalando',
                    'url': 'https://www.zalando.fr/pantalon-chino',
                    'image': 'https://example.com/pantalon-chino.jpg'
                }
            ],
            'US': [
                {
                    'name': 'Linen Dress Shirt',
                    'price': 99.99,
                    'currency': 'USD',
                    'vendor': 'Nordstrom',
                    'url': 'https://shop.nordstrom.com/linen-shirt',
                    'image': 'https://example.com/linen-shirt.jpg'
                }
            ]
        }
        
        products = products_by_country.get(country_code, products_by_country['FR'])
        
        ai_response = {
            'message': f"Pour votre {event_type}, je vous recommande un style élégant et décontracté. Voici quelques pièces parfaites pour vous :",
            'style_analysis': {
                'body_type': 'athletic',
                'color_palette': ['bleu marine', 'beige', 'blanc'],
                'style_category': 'smart casual'
            },
            'recommendations': products
        }
        
        return ai_response

class ProductRecommendationView(APIView):
    """Gestion des recommandations de produits"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Sauvegarder une recommandation de produit"""
        recommendation_data = request.data
        
        recommendation = ProductRecommendation.objects.create(
            style_assistant_id=recommendation_data['assistant_id'],
            product_name=recommendation_data['product_name'],
            description=recommendation_data['description'],
            price=recommendation_data['price'],
            currency=recommendation_data['currency'],
            vendor_name=recommendation_data['vendor_name'],
            vendor_url=recommendation_data['vendor_url'],
            product_image=recommendation_data['product_image'],
            country_code=recommendation_data['country_code'],
            affiliate_link=recommendation_data.get('affiliate_link', '')
        )
        
        return Response({
            'success': True,
            'recommendation_id': recommendation.id
        })

class MentorStatusView(APIView):
    """Statut et informations des mentors"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Récupérer le statut de mentor de l'utilisateur"""
        try:
            mentor_status = MentorStatus.objects.get(user=request.user)
        except MentorStatus.DoesNotExist:
            # Créer le statut de mentor s'il n'existe pas
            mentor_status = self.calculate_mentor_status(request.user)
        
        return Response({
            'is_mentor': mentor_status.is_mentor,
            'total_likes': mentor_status.total_likes,
            'valid_styles_count': mentor_status.valid_styles_count,
            'average_style_rating': mentor_status.average_style_rating,
            'followers_count': mentor_status.followers_count,
            'mentor_badge': mentor_status.mentor_badge,
            'mentor_since': mentor_status.mentor_since,
            'progress_to_mentor': {
                'styles_needed': max(0, 100 - mentor_status.valid_styles_count),
                'likes_needed': max(0, 1000000 - mentor_status.total_likes),
                'rating_needed': max(0, 80 - mentor_status.average_style_rating),
                'followers_needed': max(0, 10000 - mentor_status.followers_count)
            }
        })

    def calculate_mentor_status(self, user):
        """Calculer le statut de mentor pour un utilisateur"""
        total_likes = Post.objects.filter(author=user).aggregate(total=Sum('likes_count'))['total'] or 0
        valid_styles = StyleValidation.objects.filter(post__author=user, is_valid=True).count()
        avg_rating = StyleValidation.objects.filter(post__author=user, is_valid=True).aggregate(avg=Avg('rating'))['avg'] or 0
        
        # Récupérer le nombre de followers (à adapter selon votre modèle)
        followers_count = user.followers.count() if hasattr(user, 'followers') else 0
        
        is_mentor = (
            valid_styles >= 100 and
            avg_rating >= 80 and
            total_likes >= 1000000 and
            followers_count >= 10000
        )
        
        return MentorStatus.objects.create(
            user=user,
            is_mentor=is_mentor,
            total_likes=total_likes,
            valid_styles_count=valid_styles,
            average_style_rating=avg_rating,
            followers_count=followers_count,
            mentor_badge="Style Mentor" if is_mentor else "",
            mentor_since=timezone.now() if is_mentor else None
        )

class StyleValidationView(APIView):
    """Validation des styles par les utilisateurs"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Valider ou noter un style"""
        post_id = request.data.get('post_id')
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')
        
        post = get_object_or_404(Post, id=post_id)
        
        # Empêcher l'auto-validation
        if post.author == request.user:
            return Response({"error": "You cannot validate your own posts"}, status=400)
        
        # Vérifier si l'utilisateur a déjà validé ce post
        existing_validation = StyleValidation.objects.filter(
            post=post, 
            validator=request.user
        ).first()
        
        if existing_validation:
            # Mettre à jour la validation existante
            existing_validation.rating = rating
            existing_validation.comment = comment
            existing_validation.is_valid = rating >= 80
            existing_validation.save()
        else:
            # Créer une nouvelle validation
            validation = StyleValidation.objects.create(
                post=post,
                validator=request.user,
                rating=rating,
                comment=comment,
                is_valid=rating >= 80
            )
        
        return Response({
            'success': True,
            'is_valid': rating >= 80,
            'message': 'Style validated successfully'
        })

class PurchaseTransactionView(APIView):
    """Gestion des transactions d'achat"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Enregistrer une transaction d'achat"""
        recommendation_id = request.data.get('recommendation_id')
        amount = request.data.get('amount')
        currency = request.data.get('currency')
        
        recommendation = get_object_or_404(ProductRecommendation, id=recommendation_id)
        
        # Créer la transaction
        transaction = PurchaseTransaction.objects.create(
            user=request.user,
            recommendation=recommendation,
            amount=amount,
            currency=currency,
            transaction_id=str(uuid.uuid4()),
            commission_rate=0.05,  # 5% commission
            commission_amount=amount * 0.05
        )
        
        return Response({
            'success': True,
            'transaction_id': transaction.transaction_id,
            'commission_amount': transaction.commission_amount
        })

class MentorSubscriptionView(APIView):
    """Gestion des abonnements aux mentors"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """S'abonner à un mentor"""
        mentor_id = request.data.get('mentor_id')
        subscription_type = request.data.get('subscription_type', 'free')
        
        mentor = get_object_or_404(User, id=mentor_id)
        
        # Vérifier que le mentor est bien un mentor
        try:
            mentor_status = MentorStatus.objects.get(user=mentor)
            if not mentor_status.is_mentor:
                return Response({"error": "This user is not a mentor"}, status=400)
        except MentorStatus.DoesNotExist:
            return Response({"error": "This user is not a mentor"}, status=400)
        
        # Créer l'abonnement
        subscription = MentorSubscription.objects.create(
            mentor=mentor,
            subscriber=request.user,
            subscription_type=subscription_type,
            monthly_price=self.get_subscription_price(subscription_type),
            benefits=self.get_subscription_benefits(subscription_type),
            expires_at=timezone.now() + timezone.timedelta(days=30) if subscription_type != 'free' else None
        )
        
        return Response({
            'success': True,
            'subscription_id': subscription.id,
            'benefits': subscription.benefits,
            'expires_at': subscription.expires_at
        })

    def get_subscription_price(self, subscription_type):
        """Prix des abonnements"""
        prices = {
            'free': 0,
            'premium': 9.99,
            'vip': 29.99
        }
        return prices.get(subscription_type, 0)

    def get_subscription_benefits(self, subscription_type):
        """Avantages des abonnements"""
        benefits = {
            'free': ['Accès au profil public', 'Posts illimités'],
            'premium': ['Accès au profil public', 'Posts illimités', 'Messages privés avec le mentor', 'Conseils de style personnalisés'],
            'vip': ['Accès au profil public', 'Posts illimités', 'Messages privés avec le mentor', 'Conseils de style personnalisés', 'Sessions vidéo mensuelles', 'Accès exclusif aux événements']
        }
        return benefits.get(subscription_type, benefits['free'])
