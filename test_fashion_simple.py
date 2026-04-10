from ultralytics import YOLO
import requests

# Test avec une image de mode plus simple
print('🌐 Testing with a simpler fashion image...')
url = 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=600&h=800&fit=crop'
try:
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        test_image_path = 'C:/Users/rachc/style_evaluation/test_fashion3.jpg'
        with open(test_image_path, 'wb') as f:
            f.write(response.content)
        print(f'✅ Image downloaded: {test_image_path}')
        
        # Test direct avec YOLO
        model_path = 'C:/Users/rachc/style_evaluation/runs/train/fashionpedia_exp2/weights/best.pt'
        model = YOLO(model_path)
        results = model(test_image_path, conf=0.15)  # Baisser le seuil de confiance
        
        print(f'🔍 Direct YOLO results (conf=0.15):')
        for i, result in enumerate(results):
            if result.boxes is not None:
                for j, box in enumerate(result.boxes):
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    class_name = model.names[class_id]
                    print(f'  Detection {j+1}: {class_name} (confidence: {confidence:.3f})')
            else:
                print('  No detections')
                
        # Test avec le système complet
        from api.ai.evaluate_style import evaluate_image_style
        result = evaluate_image_style(test_image_path)
        if result['success']:
            print(f'\n📊 Complete evaluation:')
            print(f'Style: {result["detected_style"]}')
            print(f'Score: {result["final_score"]}/100')
            print(f'Items: {result["clothing_items"]}')
        else:
            print(f'❌ Complete evaluation failed: {result.get("error")}')
    else:
        print(f'❌ Download failed: HTTP {response.status_code}')
        
except Exception as e:
    print(f'❌ Error: {e}')
