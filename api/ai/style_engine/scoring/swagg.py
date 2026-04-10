# api/ai/style_engine/scoring/swagg.py

from ..style_rules import STYLE_RULES


def score_swagg(normalized_items, accessories, color_analysis=None, fit_level="clean"):
    """
    normalized_items : ['tshirt', 'pants', 'crocs']
    accessories      : ['watch', 'chain']
    color_analysis   : {
        "ai_harmony": True,
        "circle_combo": True,
        "matching": True,
        "global_harmony": True
    }
    fit_level        : clean | average | bad
    """

    rules = STYLE_RULES["swagg"]
    score = 0
    details = {}

    # ─────────────────────────────
    # 1. PRÉSENCE MINIMUM (20 pts)
    # ─────────────────────────────
    has_tshirt = "tshirt" in normalized_items
    has_pants = "pants" in normalized_items

    footwear = None
    for item in normalized_items:
        if item in ["sneaker", "shoe", "boot", "crocs", "sandals"]:
            footwear = item
            break

    presence_score = 0

    if has_tshirt and has_pants and footwear:
        if footwear in rules["footwear_rules"]["ideal"]:
            presence_score = 20
        elif footwear in rules["footwear_rules"]["acceptable"]:
            presence_score = 15   # ✅ règle crocs / tapettes
        else:
            presence_score = 15   # sécurité
    else:
        presence_score = 0

    score += presence_score
    details["presence"] = presence_score

    # ─────────────────────────────
    # 2. COHÉRENCE TENUE (20 pts)
    # ─────────────────────────────
    coherence = 0
    if has_tshirt:
        coherence += rules["coherence"]["tshirt"]
    if has_pants:
        coherence += rules["coherence"]["pants"]
    if footwear:
        coherence += rules["coherence"]["footwear"]

    coherence = min(coherence, rules["coherence"]["max"])
    score += coherence
    details["coherence"] = coherence

    # ─────────────────────────────
    # 3. COULEURS & HARMONIE (20 pts)
    # ─────────────────────────────
    color_score = 0
    if color_analysis:
        if color_analysis.get("ai_harmony"):
            color_score += rules["colors"]["ai_harmony"]
        if color_analysis.get("circle_combo"):
            color_score += rules["colors"]["circle_combo"]
        if color_analysis.get("matching"):
            color_score += rules["colors"]["matching_bonus"]
        if color_analysis.get("global_harmony"):
            color_score += rules["colors"]["global_harmony"]

    color_score = min(color_score, rules["colors"]["max"])
    score += color_score
    details["colors"] = color_score

    # ─────────────────────────────
    # 4. PROPRETÉ & FIT (20 pts)
    # ─────────────────────────────
    fit_score = rules["cleanliness_fit"].get(fit_level, 0)
    score += fit_score
    details["fit"] = fit_score

    # ─────────────────────────────
    # 5. ESTHÉTIQUE (10 pts)
    # (IA globale, placeholder pour l’instant)
    # ─────────────────────────────
    aesthetic_score = rules["aesthetic"]["max"]
    score += aesthetic_score
    details["aesthetic"] = aesthetic_score

    # ─────────────────────────────
    # 6. ACCESSOIRES (15 pts max)
    # ─────────────────────────────
    acc_score = 0
    for acc in accessories:
        if acc in ["hat", "cap", "bonnet", "durag", "cagoule"]:
            acc_score += rules["accessories"]["headwear"]
        else:
            acc_score += rules["accessories"]["small"]

    acc_score = min(acc_score, rules["accessories"]["max"])
    score += acc_score
    details["accessories"] = acc_score

    # ─────────────────────────────
    # TOTAL
    # ─────────────────────────────
    score = min(score, 100)
    details["total"] = score

    return score, details
