# api/ai/style_engine/engine.py

from .colors.engine import analyze_colors
from .profiles import STYLE_PROFILES
from .rules import correct_footwear, infer_accessories
from .scoring import (
    score_clothes,
    score_accessories,
    score_footwear,
    score_fitness,
    score_coherence
)


class StyleEngine:

    def __init__(self, yolo_detections: list):
        """
        yolo_detections = [
          {"class": "tshirt", "confidence": 0.88},
          {"class": "pants", "confidence": 0.91},
          {"class": "shoe", "confidence": 0.84}
        ]
        """
        self.raw_detections = yolo_detections
        self.detected_classes = [d["class"] for d in yolo_detections]

    def normalize(self):
        """Correction sémantique"""
        footwear = correct_footwear(self.detected_classes)

        normalized = set(self.detected_classes)
        normalized.discard("shoe")
        normalized.add(footwear)

        return list(normalized)

    def infer_accessories(self):
        return infer_accessories(self.detected_classes)

    def detect_style_profile(self):
        scores = {}

        normalized = self.normalize()
        inferred_accessories = self.infer_accessories()

        for profile, data in STYLE_PROFILES.items():
            score = 0

            for item in normalized:
                if item in data["preferred_items"]:
                    score += 2

            for acc in inferred_accessories:
                if acc in data["accessories"]:
                    score += 1

            scores[profile] = score

        best_profile = max(scores, key=scores.get)
        return best_profile, scores

    def analyze(self, image_path):
        """
        Analyse complète de la tenue :
        - Normalisation des classes
        - Détection des accessoires
        - Détection du profil de style
        - Analyse automatique des couleurs depuis l'image
        - Calcul du score total
        """
        normalized = self.normalize()
        accessories = self.infer_accessories()
        profile, scores = self.detect_style_profile()

        # Analyse des couleurs automatiquement
        color_data = analyze_colors(image_path)

        total_score = (
            score_clothes(normalized)
            + score_accessories(accessories)
            + score_footwear(normalized)
            + score_fitness(normalized)
            + score_coherence(normalized)
            + color_data["color_score"]  # ajout score couleur
        )

        return {
            "normalized_items": normalized,
            "inferred_accessories": accessories,
            "style_profile": profile,
            "style_score": total_score,
            "details": {
                "clothes": score_clothes(normalized),
                "accessories": score_accessories(accessories),
                "footwear": score_footwear(normalized),
                "fitness": score_fitness(normalized),
                "coherence": score_coherence(normalized),
                "colors": color_data
            }
        }
