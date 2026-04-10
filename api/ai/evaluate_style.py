"""
Évaluation complète du style avec YOLO et règles de notation
Ce script connecte le backend Django avec l'environnement YOLO
"""
import os
import sys
import json

# Ajouter le chemin de yolo_env au PYTHONPATH
yolo_env_path = r"C:\Users\rachc\yolo_env\Lib\site-packages"
if yolo_env_path not in sys.path:
    sys.path.insert(0, yolo_env_path)

from api.ai.yolo.yolo_detector import YOLODetector
from api.ai.scoring import compute_scores

def evaluate_image_style(image_path, model_path=None, conf_threshold=0.25):
    """
    Évalue complètement une image avec YOLO et les règles de notation
    
    Args:
        image_path: Chemin de l'image à évaluer
        model_path: Chemin du modèle YOLO (optionnel)
        conf_threshold: Seuil de confiance (défaut: 0.25)
    
    Returns:
        dict: Résultat d'évaluation avec scores détaillés
    """
    try:
        print(f"=== DÉBUT ÉVALUATION YOLO ===")
        print(f"Image path: {image_path}")
        print(f"Model path: {model_path}")
        print(f"Conf threshold: {conf_threshold}")
        
        # 1. Détecter les vêtements avec YOLO
        print("Création du détecteur YOLO...")
        detector = YOLODetector(model_path=model_path, use_external_env=True)
        
        print("Lancement de la détection...")
        detections = detector.detect(image_path, conf_threshold)
        print(f"Détections brutes: {detections}")
        
        if not detections:
            print(f"Aucune détection YOLO pour {image_path}")
            return {
                "success": False,
                "error": "No clothing detected",
                "final_score": 0
            }
        
        print(f"Nombre de détections: {len(detections)}")
        for i, det in enumerate(detections):
            print(f"  Détection {i+1}: {det}")
        
        # 2. Extraire les informations des détections
        clothing_items = []
        accessories = []
        colors = []
        
        for detection in detections:
            class_name = detection.get("class", "")
            confidence = detection.get("confidence", 0)
            
            # Classifier les items
            if any(acc in class_name for acc in ["hat", "cap", "watch", "necklace", "chain", "ring", "earrings", "bracelet", "bonnet", "durag"]):
                accessories.append(class_name)
            else:
                clothing_items.append(class_name)
            
            # TODO: Extraire les couleurs (nécessite un modèle de couleur séparé)
            # Pour l'instant, on utilise des couleurs par défaut
            if "blue" in class_name or "jean" in class_name:
                colors.append("blue")
            elif "black" in class_name:
                colors.append("black")
            elif "white" in class_name:
                colors.append("white")
            elif "red" in class_name:
                colors.append("red")
        
        # 3. Détecter le style dominant
        detected_style = detect_dominant_style(clothing_items)
        
        # 4. Évaluer la posture et la propreté (simulation pour l'instant)
        posture_quality = "good"  # TODO: utiliser un modèle de posture
        cleanliness = "good"     # TODO: utiliser un modèle de propreté
        
        # 5. Calculer les scores avec les règles complètes
        scores = compute_scores(
            detections=clothing_items,
            accessories=accessories,
            clothing_colors=colors,
            accessory_colors=[],  # TODO: extraire des couleurs d'accessoires
            detected_style=detected_style,
            posture_quality=posture_quality,
            cleanliness=cleanliness
        )
        
        # 6. Ajouter les informations de détection
        result = {
            "success": True,
            "detections": detections,
            "detected_style": detected_style,
            "clothing_items": clothing_items,
            "accessories": accessories,
            "colors": colors,
            **scores  # Ajoute tous les scores calculés
        }
        
        print(f"✅ Évaluation réussie: {scores['final_score']}/100 (Style: {detected_style})")
        return result
        
    except Exception as e:
        print(f"❌ Erreur lors de l'évaluation: {e}")
        return {
            "success": False,
            "error": str(e),
            "final_score": 0
        }

def detect_dominant_style(clothing_items):
    """
    Détecte le style dominant à partir des vêtements détectés
    """
    items_str = " ".join(clothing_items).lower()
    
    # Règles de détection de style
    style_rules = {
        "Swagg": ["t-shirt", "tshirt", "jean", "jeans", "sneaker", "shoe"],
        "Professionnel": ["shirt", "pantalon", "trousers", "suit", "blazer"],
        "Traditionnel": ["trad", "boubou", "caftan"],
        "Sportif": ["jogging", "tracksuit", "short", "sweat", "leggings"],
        "Chic": ["dress", "suit", "blazer"],
        "Casual": ["t-shirt", "jean", "casual"]
    }
    
    # Compter les correspondances pour chaque style
    style_scores = {}
    for style, keywords in style_rules.items():
        score = sum(1 for keyword in keywords if keyword in items_str)
        if score > 0:
            style_scores[style] = score
    
    # Retourner le style avec le plus de correspondances
    if style_scores:
        return max(style_scores, key=style_scores.get)
    else:
        return "Casual"  # Style par défaut

# Point d'entrée pour les tests
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python evaluate_style.py <image_path> [model_path]"}))
        sys.exit(1)
    
    image_path = sys.argv[1]
    model_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    result = evaluate_image_style(image_path, model_path)
    print(json.dumps(result, indent=2))
