import os
import subprocess
import json
import sys

class YOLODetector:
    """
    YOLO Detector qui utilise yolo_env via subprocess
    Permet d'utiliser YOLO depuis Django (venv) en appelant yolo_env
    """
    
    def __init__(self, model_path=None, use_external_env=True):
        """
        Initialize YOLO detector
        
        Args:
            model_path: Path to YOLO model file
            use_external_env: If True, use yolo_env via subprocess. If False, try direct import (requires YOLO in current env)
        """
        self.model_path = model_path
        self.use_external_env = use_external_env
        
        # Si aucun modèle spécifié, utiliser le modèle entraîné Fashionpedia
        if model_path is None:
            base_dir = "C:/Users/rachc/style_evaluation"
            trained_model = os.path.join(base_dir, "runs", "train", "fashionpedia_exp2", "weights", "best.pt")
            if os.path.exists(trained_model):
                self.model_path = trained_model
                print(f"✅ Using trained Fashionpedia model: {self.model_path}")
            else:
                # Fallback vers le modèle par défaut
                self.model_path = os.path.join(base_dir, "yolo11n.pt")
                print(f"⚠️ Using default model: {self.model_path}")
        
        # Trouver le chemin de yolo_env
        if use_external_env:
            # Utiliser le chemin direct vers yolo_env
            yolo_env_path = r"C:\Users\rachc\yolo_env"
            
            print(f"Recherche de yolo_env dans: {yolo_env_path}")
            
            if os.path.exists(yolo_env_path):
                print("yolo_env trouvé!")
                # Windows
                if sys.platform == "win32":
                    self.python_exe = os.path.join(yolo_env_path, "Scripts", "python.exe")
                else:
                    # Linux/Mac
                    self.python_exe = os.path.join(yolo_env_path, "bin", "python")
                
                print(f"Python executable: {self.python_exe}")
                
                if not os.path.exists(self.python_exe):
                    print(f"Warning: Python executable not found in yolo_env: {self.python_exe}")
                    self.python_exe = None
                else:
                    print("Python executable trouvé!")
            else:
                print(f"Warning: yolo_env not found at {yolo_env_path}")
                self.python_exe = None
        else:
            # Essayer d'importer directement (si YOLO est dans l'environnement actuel)
            try:
                from ultralytics import YOLO
                import torch
                self._yolo_module = YOLO
                
                try:
                    self.model = YOLO(self.model_path)
                    self.use_external_env = False
                except Exception as e:
                    print(f"Warning: Could not load YOLO model: {e}")
                    self.model = None
            except ImportError:
                print("Warning: YOLO not available in current environment, will use external env")
                self.use_external_env = True
    
    def detect(self, image_path, conf_threshold=0.25):
        """
        Detect clothes in an image
        
        Args:
            image_path: Path to the image file
            conf_threshold: Confidence threshold for detections (default: 0.25)
        
        Returns:
            list: List of detections with format [{"class": str, "confidence": float}, ...]
        """
        if self.use_external_env and self.python_exe:
            # Utiliser yolo_env via subprocess
            return self._detect_via_subprocess(image_path, conf_threshold)
        elif not self.use_external_env and hasattr(self, 'model') and self.model:
            # Utiliser YOLO directement
            return self._detect_direct(image_path, conf_threshold)
        else:
            print("Warning: YOLO not available, returning empty detections")
            return []
    
    def _detect_via_subprocess(self, image_path, conf_threshold=0.25):
        """
        Détecte via subprocess en utilisant yolo_env
        """
        try:
            # Chemin du script wrapper
            wrapper_script = os.path.join(os.path.dirname(__file__), "yolo_wrapper.py")
            
            if not os.path.exists(wrapper_script):
                print(f"Error: yolo_wrapper.py not found at {wrapper_script}")
                return []
            
            # Construire la commande
            cmd = [self.python_exe, wrapper_script, image_path]
            if self.model_path:
                cmd.append(self.model_path)
                cmd.append(str(conf_threshold))
            else:
                # If no model path, we still need to pass the confidence threshold
                cmd.append(str(conf_threshold))
            
            # Exécuter
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30  # Timeout de 30 secondes
            )
            
            if result.returncode != 0:
                print(f"Error running YOLO: {result.stderr}")
                return []
            
            # Parser le JSON
            try:
                detections = json.loads(result.stdout)
                if isinstance(detections, dict) and "error" in detections:
                    print(f"YOLO error: {detections['error']}")
                    return []
                return detections
            except json.JSONDecodeError as e:
                print(f"Error parsing YOLO output: {e}")
                print(f"Output: {result.stdout}")
                return []
        
        except subprocess.TimeoutExpired:
            print("YOLO detection timed out")
            return []
        except Exception as e:
            print(f"Error in subprocess detection: {e}")
            return []
    
    def _detect_direct(self, image_path, conf_threshold=0.25):
        """
        Détecte directement si YOLO est dans l'environnement actuel
        """
        try:
            results = self.model(image_path, conf=conf_threshold)
            
            detections = []
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        class_name = self.model.names[class_id] if hasattr(self.model, 'names') else str(class_id)
                        
                        detections.append({
                            "class": class_name.lower(),
                            "confidence": confidence
                        })
            
            return detections
        
        except Exception as e:
            print(f"Error during YOLO detection: {e}")
            return []

