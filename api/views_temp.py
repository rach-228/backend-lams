from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model

User = get_user_model()

class MentorStatusTempView(APIView):
    """Vue temporaire pour le statut de mentor"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Retourner des données temporaires pour le statut de mentor"""
        # Simulation de données pour tester
        return Response({
            'is_mentor': False,
            'total_likes': 0,
            'valid_styles_count': 0,
            'average_style_rating': 0.0,
            'followers_count': 0,
            'mentor_badge': '',
            'mentor_since': None,
            'progress_to_mentor': {
                'styles_needed': 100,
                'likes_needed': 1000000,
                'rating_needed': 80.0,
                'followers_needed': 10000
            }
        })

class StyleAssistantTempView(APIView):
    """Vue temporaire pour l'assistant IA style"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Retourner l'historique des conversations (vide pour le moment)"""
        return Response({
            'assistants': []
        })

    def post(self, request):
        """Simuler une réponse de l'assistant IA"""
        event_type = request.data.get('event_type', 'casual')
        message = request.data.get('message', '')
        
        # Simulation de réponse IA
        ai_response = {
            'message': f"Pour votre {event_type}, je vous recommande un style élégant et décontracté. Voici quelques pièces parfaites pour vous :",
            'style_analysis': {
                'body_type': 'athletic',
                'color_palette': ['bleu marine', 'beige', 'blanc'],
                'style_category': 'smart casual'
            },
            'recommendations': [
                {
                    'name': 'Chemise en lin élégante',
                    'price': 89.99,
                    'currency': 'EUR',
                    'vendor_name': 'La Redoute',
                    'vendor_url': 'https://www.laredoute.fr/chemise-lin',
                    'product_image': 'https://example.com/chemise-lin.jpg'
                },
                {
                    'name': 'Pantalon chino beige',
                    'price': 129.99,
                    'currency': 'EUR',
                    'vendor_name': 'Zalando',
                    'vendor_url': 'https://www.zalando.fr/pantalon-chino',
                    'product_image': 'https://example.com/pantalon-chino.jpg'
                }
            ]
        }
        
        return Response({
            'ai_response': ai_response,
            'conversation_id': 1,
            'recommendations': ai_response.get('recommendations', [])
        })
