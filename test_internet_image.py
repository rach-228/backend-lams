import requests
from PIL import Image
import os
from api.ai.yolo.yolo_detector import YOLODetector
from api.ai.evaluate_style import evaluate_image_style

# Télécharger une image de mode depuis internet
print('🌐 Downloading fashion image from internet...')
url = 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800&h=1200&fit=crop'
try:
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        # Sauvegarder l'image
        test_image_path = 'C:/Users/rachc/style_evaluation/test_fashion_internet.jpg'
        with open(test_image_path, 'wb') as f:
            f.write(response.content)
        print(f'✅ Image downloaded: {test_image_path}')
        
        # Tester la détection
        print('\n🔍 Testing YOLO detection...')
        detector = YOLODetector()
        detections = detector.detect(test_image_path, conf_threshold=0.25)
        print(f'Detections: {detections}')
        
        # Test complet avec scoring
        print('\n📊 Running complete style evaluation...')
        result = evaluate_image_style(test_image_path)
        
        if result['success']:
            print(f'\n✅ Evaluation successful!')
            print(f'Style: {result["detected_style"]}')
            print(f'Score: {result["final_score"]}/100')
            print(f'Clothing items: {result["clothing_items"]}')
            print(f'Accessories: {result["accessories"]}')
            
            # Scores détaillés
            print(f'\n📈 Detailed scores:')
            for key in ['style_score', 'harmony_score', 'coherence_score', 'cleanliness_score', 'posture_score', 'accessories_score']:
                if key in result:
                    print(f'  {key}: {result[key]}')
        else:
            print(f'❌ Evaluation failed: {result.get("error", "Unknown error")}')
    else:
        print(f'❌ Download failed: HTTP {response.status_code}')
        
except Exception as e:
    print(f'❌ Error: {e}')
