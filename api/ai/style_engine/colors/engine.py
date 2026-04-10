# api/ai/style_engine/colors/engine.py

from .extractor import extract_dominant_colors
from .utils import rgb_to_hsv_angle
from .harmony import detect_harmony
from .swagg_rules import SWAGG_COLOR_RULES

def color_difference(c1, c2):
    # Différence simple entre deux couleurs RGB
    return sum(abs(a - b) for a, b in zip(c1, c2))

def analyze_colors(image_path):
    """
    Analyse automatique des couleurs sur une image réelle.
    Renvoie score, couleurs dominantes, harmonie, etc.
    """
    colors = extract_dominant_colors(image_path)  # RGB
    if not colors or len(colors) == 0:
        # si image vide ou non lisible
        return {
            "dominant_colors": [],
            "hues": [],
            "harmony": "none",
            "color_score": 0
        }

    # Limiter à 3 couleurs max
    if len(colors) > 3:
        colors = colors[:3]
        malus_extra_colors = 5
    else:
        malus_extra_colors = 0

    # Convertir RGB → HSV pour analyse d’harmonie
    hues = []
    for rgb in colors:
        h, s, v = rgb_to_hsv_angle(rgb)
        hues.append(h)

    # Score d’harmonie via règles Swagg
    harmony = detect_harmony(hues)
    score = SWAGG_COLOR_RULES.get(harmony, 0)

    # Vérifier la force du haut > bas et au moins 2 couleurs similaires
    # Ici on prend : top = first couleur, bottom = second, shoes = troisième
    top, bottom, *rest = colors + [None] * (3 - len(colors))
    bonus_similarity = 0
    if top and bottom and color_difference(top, bottom) < 40:
        bonus_similarity += 5
    if top and rest and color_difference(top, rest[0]) < 40:
        bonus_similarity += 5
    if bonus_similarity > 0:
        score += bonus_similarity

    # Malus si trop de couleurs
    score -= malus_extra_colors

    # Clamp sur 0-20 pts
    score = max(0, min(20, score))

    return {
        "dominant_colors": colors,
        "hues": hues,
        "harmony": harmony,
        "color_score": score
    }
