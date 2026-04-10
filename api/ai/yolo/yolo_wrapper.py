"""
Wrapper script pour utiliser YOLO depuis yolo_env
Ce script est appelé depuis Django (venv) mais s'exécute dans yolo_env
"""
import sys
import json
import os

# Ce script doit être exécuté avec l'interpréteur Python de yolo_env
try:
    from ultralytics import YOLO
    import torch
    
    def detect_clothes(image_path, model_path=None, conf_threshold=0.25):
        """
        Détecte les vêtements dans une image
        """
        if model_path is None:
            # Chercher le modèle dans plusieurs emplacements
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            model_path = os.path.join(base_dir, "yolo11n.pt")
            
            if not os.path.exists(model_path):
                # Essayer dans le dossier parent
                parent_dir = os.path.dirname(base_dir)
                model_path = os.path.join(parent_dir, "yolo11n.pt")
            
            if not os.path.exists(model_path):
                return []
        
        try:
            model = YOLO(model_path)
            # Suppress YOLO verbose output by setting verbose=False
            results = model(image_path, conf=conf_threshold, verbose=False)
            
            detections = []
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        class_name = model.names[class_id] if hasattr(model, 'names') else str(class_id)
                        
                        detections.append({
                            "class": class_name.lower(),
                            "confidence": confidence
                        })
            
            return detections
        
        except Exception as e:
            print(f"Error during YOLO detection: {e}", file=sys.stderr)
            return []
    
    # Mode CLI : appelé depuis la ligne de commande
    if __name__ == "__main__":
        if len(sys.argv) < 2:
            print(json.dumps({"error": "Usage: python yolo_wrapper.py <image_path> [model_path] [conf_threshold]"}))
            sys.exit(1)
        
        image_path = sys.argv[1]
        if len(sys.argv) == 2:
            # Only image path provided
            model_path = None
            conf_threshold = 0.25
        elif len(sys.argv) == 3:
            # Image path + either model_path or conf_threshold
            # Try to parse as float first (conf_threshold)
            try:
                conf_threshold = float(sys.argv[2])
                model_path = None
            except ValueError:
                # It's a model path
                model_path = sys.argv[2]
                conf_threshold = 0.25
        else:
            # Image path + model_path + conf_threshold
            model_path = sys.argv[2] if sys.argv[2] else None
            conf_threshold = float(sys.argv[3])
        
        detections = detect_clothes(image_path, model_path, conf_threshold)
        print(json.dumps(detections))

except ImportError as e:
    # Si on n'est pas dans yolo_env, retourner une erreur
    print(json.dumps({"error": f"YOLO not available: {e}"}), file=sys.stderr)
    sys.exit(1)




