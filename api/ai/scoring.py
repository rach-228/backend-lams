# api/ai/scoring.py
from collections import Counter

MAX = {
    "style_score": 20,
    "harmony_score": 20,
    "coherence_score": 20,
    "cleanliness_score": 20,
    "posture_score": 10,
    "accessories_score": 15,
    "elegance_score": 10
}

STYLE_PRESENCE = {
    "Swagg": 20,
    "Traditionnel": 20,
    "Professionnel": 20,
    "Casual": 20,
    "Sportif": 20,
    "Chic": 20,
}

def has_item(labels, keywords):
    labels_join = " ".join([l.lower() for l in labels])
    for kw in keywords:
        if kw.lower() in labels_join:
            return True
    return False

def compute_color_bonus(clothing_colors, accessory_colors):
    """
    Retourne (bonus_color_assort, bonus_harmony)
    - bonus_color_assort : bonus si couleur dominante répétée
    - bonus_harmony : bonus si palette réduite (<=3 couleurs)
    """
    if not clothing_colors:
        return 0, 0
    c = Counter([c.lower() for c in clothing_colors if c])
    most_common = c.most_common(1)
    bonus_color_assort = 5 if most_common and most_common[0][1] >= 2 else 0
    palette_size = len(set([c.lower() for c in clothing_colors if c]))
    bonus_harmony = 5 if palette_size <= 3 else 0
    return bonus_color_assort, bonus_harmony

def compute_scores(
    detections,
    accessories,
    clothing_colors=None,
    accessory_colors=None,
    detected_style="Unknown",
    posture_quality="good",
    cleanliness="good"
):
    """
    Entrées:
      - detections: list of labels (strings)
      - accessories: list of accessory labels (strings)
      - clothing_colors: list of color strings (can be empty)
      - accessory_colors: list of color strings
      - detected_style: str (nom du style détecté)
      - posture_quality: "good"/"medium"/"bad"
      - cleanliness: "good"/"medium"/"bad"

    Retour:
      dict prêt à être utilisé pour créer ScoreDetails (noms = champs DB)
    """
    labels = [l.lower() for l in (detections or [])]
    acc = [a.lower() for a in (accessories or [])]
    clothing_colors = clothing_colors or []
    accessory_colors = accessory_colors or []

    # ---- STYLE SCORE ----
    style_score = 0
    core_ok = False
    ds = detected_style or "Unknown"

    if ds in STYLE_PRESENCE:
        if ds == "Swagg":
            core_ok = has_item(labels, ["t-shirt", "tshirt", "tee"]) and has_item(labels, ["jean", "jeans"]) and has_item(labels, ["sneaker", "shoe", "boot"])
        elif ds == "Professionnel":
            core_ok = has_item(labels, ["shirt", "pantalon", "trousers", "suit", "blazer"])
        elif ds == "Traditionnel":
            core_ok = any("trad" in l or "boubou" in l or "caftan" in l for l in labels)
        elif ds == "Sportif":
            core_ok = has_item(labels, ["jogging", "tracksuit", "short", "sweat", "leggings"])
        elif ds == "Chic":
            core_ok = has_item(labels, ["dress", "suit", "blazer"])
        else:
            core_ok = len(labels) >= 2

        style_score = STYLE_PRESENCE.get(ds, 20) if core_ok else int(STYLE_PRESENCE.get(ds, 20) * 0.5)
    else:
        style_score = 10 if len(labels) >= 3 else 5

    style_score = max(0, min(int(style_score), MAX["style_score"]))

    # ---- COHERENCE SCORE (fit / cohérence tenue) ----
    # Si on a au moins haut+bas+chaussures -> max
    if has_item(labels, ["t-shirt", "shirt", "polo", "dress", "top"]) and has_item(labels, ["jean", "trousers", "pants", "skirt", "short"]) and has_item(labels, ["sneaker", "shoe", "boot", "loafer"]):
        coherence_score = MAX["coherence_score"]
    else:
        # Progression en fonction du nombre d'items détectés (0..4 -> 0..max)
        coherence_score = int(MAX["coherence_score"] * min(1.0, max(0.0, len(labels) / 4.0)))
        coherence_score = max(0, min(coherence_score, MAX["coherence_score"]))

    # ---- COLOR BONUSES ----
    bonus_color_assort, bonus_harmony = compute_color_bonus(clothing_colors, accessory_colors)

    # harmony_score : base moyenne + bonus (capée)
    base_harmony = int(MAX["harmony_score"] * 0.5)  # base neutre
    harmony_score = base_harmony + bonus_harmony + int(bonus_color_assort / 2)
    harmony_score = max(0, min(harmony_score, MAX["harmony_score"]))

    # ---- CLEANLINESS ----
    if cleanliness == "good":
        cleanliness_score = MAX["cleanliness_score"]
    elif cleanliness == "medium":
        cleanliness_score = int(MAX["cleanliness_score"] * 0.5)
    else:
        cleanliness_score = 0

    # ---- POSTURE ----
    if posture_quality == "good":
        posture_score = MAX["posture_score"]
    elif posture_quality == "medium":
        posture_score = int(MAX["posture_score"] * 0.5)
    else:
        posture_score = 0

    # ---- ACCESSORIES ----
    accessories_score = 0
    # big accessories
    if any(x in acc for x in ["hat", "cap", "bonnet", "durag", "hood"]):
        accessories_score += 5
    # small jewelry items
    small_acc = sum(1 for x in acc if x in ["chain", "necklace", "watch", "bracelet", "ring", "earrings"])
    accessories_score += min(small_acc * 2, MAX["accessories_score"])  # 2 points par petit accessoire, cap à max
    accessories_score = max(0, min(accessories_score, MAX["accessories_score"]))

    # ---- ELEGANCE (composite) ----
    # normalized coherence + cleanliness + style contribution scaled to elegance max
    elegance_norm = (coherence_score + cleanliness_score + style_score) / (MAX["coherence_score"] + MAX["cleanliness_score"] + MAX["style_score"] + 0.0)
    elegance_score = int(elegance_norm * MAX["elegance_score"])
    elegance_score = max(0, min(elegance_score, MAX["elegance_score"]))

    # ---- MALUS palette trop grande ----
    palette_size = len(set([c.lower() for c in clothing_colors if c]))
    malus_incoherence = 0
    if palette_size >= 5:
        malus_incoherence = min(5, palette_size - 3)

    # ---- FINAL weighted score -> 0..100 (on garde plafonnement)
    weighted = (
        (style_score / MAX["style_score"]) * 20.0 +
        (harmony_score / MAX["harmony_score"]) * 20.0 +
        (coherence_score / MAX["coherence_score"]) * 20.0 +
        (cleanliness_score / MAX["cleanliness_score"]) * 20.0 +
        (posture_score / MAX["posture_score"]) * 10.0 +
        (accessories_score / MAX["accessories_score"]) * 10.0
    )
    final_score = int(min(100, max(0, weighted + elegance_score + bonus_color_assort + bonus_harmony - malus_incoherence)))

    return {
        "style_score": int(style_score),
        "harmony_score": int(harmony_score),
        "coherence_score": int(coherence_score),
        "cleanliness_score": int(cleanliness_score),
        "posture_score": int(posture_score),
        "accessories_score": int(accessories_score),
        "elegance_score": int(elegance_score),
        "bonus_color_assort": int(bonus_color_assort),
        "bonus_harmony": int(bonus_harmony),
        "malus_incoherence": int(malus_incoherence),
        "final_score": int(final_score),
    }
