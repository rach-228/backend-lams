from api.ai.style_engine.engine import StyleEngine

# Exemple : on simule la détection YOLO
yolo_detections = [
    {"class": "tshirt", "confidence": 0.95},
    {"class": "pants", "confidence": 0.9},
    {"class": "shoe", "confidence": 0.88},
    {"class": "watch", "confidence": 0.85}
]

engine = StyleEngine(yolo_detections)
result = engine.analyze("ma_photo.jpg")  # <- ici la vraie image

print(result)
