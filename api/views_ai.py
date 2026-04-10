# API endpoint pour l'analyse de style avec IA
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
import tempfile
from api.ai.evaluate_style import evaluate_image_style
from api.ai.yolo.yolo_detector import YOLODetector

@csrf_exempt
@require_http_methods(["POST"])
def analyze_style(request):
    """
    Endpoint pour analyser une photo avec l'IA de style
    Retourne le score de style et les détails de l'analyse
    """
    try:
        if 'image' not in request.FILES:
            return JsonResponse({
                'success': False,
                'error': 'Aucune image fournie'
            }, status=400)
        
        image_file = request.FILES['image']
        
        # Vérifier le type de fichier
        if not image_file.content_type.startswith('image/'):
            return JsonResponse({
                'success': False,
                'error': 'Le fichier doit être une image'
            }, status=400)
        
        # Vérifier la taille (max 10MB)
        if image_file.size > 10 * 1024 * 1024:
            return JsonResponse({
                'success': False,
                'error': 'L\'image ne doit pas dépasser 10MB'
            }, status=400)
        
        # Sauvegarder temporairement l'image
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            for chunk in image_file.chunks():
                temp_file.write(chunk)
            temp_image_path = temp_file.name
        
        try:
            # Analyser l'image avec l'IA
            result = evaluate_image_style(temp_image_path)
            
            if result['success']:
                # Nettoyer les résultats pour le frontend
                cleaned_result = {
                    'success': True,
                    'final_score': result.get('final_score', 0),
                    'detected_style': result.get('detected_style', 'Unknown'),
                    'clothing_items': result.get('clothing_items', []),
                    'accessories': result.get('accessories', []),
                    'style_score': result.get('style_score', 0),
                    'harmony_score': result.get('harmony_score', 0),
                    'coherence_score': result.get('coherence_score', 0),
                    'cleanliness_score': result.get('cleanliness_score', 0),
                    'posture_score': result.get('posture_score', 0),
                    'accessories_score': result.get('accessories_score', 0),
                    'elegance_score': result.get('elegance_score', 0),
                    'colors': result.get('colors', []),
                    'detections_count': len(result.get('detections', []))
                }
                
                return JsonResponse(cleaned_result)
            else:
                return JsonResponse({
                    'success': False,
                    'error': result.get('error', 'Erreur lors de l\'analyse')
                }, status=500)
        
        finally:
            # Nettoyer le fichier temporaire
            try:
                os.unlink(temp_image_path)
            except:
                pass
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def test_ai(request):
    """
    Endpoint de test pour vérifier que l'IA fonctionne
    """
    try:
        # Test avec une image connue
        test_image_path = "C:/Users/rachc/style_evaluation/tof.jpg"
        
        if os.path.exists(test_image_path):
            result = evaluate_image_style(test_image_path)
            
            if result['success']:
                return JsonResponse({
                    'success': True,
                    'message': 'IA fonctionne correctement',
                    'test_result': {
                        'final_score': result.get('final_score', 0),
                        'detected_style': result.get('detected_style', 'Unknown'),
                        'detections_count': len(result.get('detections', []))
                    }
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': "L'IA a échoué lors du test",
                    'details': result.get('error', 'Erreur inconnue')
                }, status=500)
        else:
            return JsonResponse({
                'success': False,
                'error': 'Image de test non trouvée'
            }, status=404)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Erreur lors du test: {str(e)}'
        }, status=500)
