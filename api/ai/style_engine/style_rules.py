# api/ai/style_engine/style_rules.py

STYLE_RULES = {

    "swagg": {
        "presence_required": {
            "items": ["tshirt", "pants", "footwear"],
            "score": 20
        },

        "colors": {
            "max": 20,
            "ai_harmony": 10,
            "circle_combo": 5,
            "matching_bonus": 5,
            "global_harmony": 5
        },

        "coherence": {
            "tshirt": 7,
            "pants": 7,
            "footwear": 6,
            "max": 20
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        },

        "aesthetic": {
            "max": 10
        },

        "accessories": {
            "headwear": 5,   # chapeau, bonnet, durag, cagoule
            "small": 1,      # montre, chaîne, bracelet
            "max": 15
        },

        "footwear_rules": {
            "ideal": ["sneaker", "shoe", "boot"],
            "acceptable": ["crocs"],      # ⚠️ règle spéciale validée
            "forbidden": ["sandals"]
        }
    },

    "casual": {
        "presence_required": {
            "items": ["tshirt", "pants", "footwear"],
            "score": 20
        },

        "colors": {
            "max": 20,
            "ai_harmony": 10,
            "palette": 5,
            "matching_bonus": 5,
            "global_harmony": 5,
            "malus_incoherence": -5
        },

        "coherence": {
            "all_good": 20,
            "partial": 10,
            "bad": 0
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        },

        "accessories": {
            "full": 15,
            "partial": 7,
            "none": 0
        }
    },

    "sportif": {
        "presence_required": {
            "items": ["sweat", "jogging", "sneaker"],
            "score": 20
        },

        "adaptation": {
            "full": 25,
            "partial": 15,
            "bad": 5
        },

        "colors": {
            "ai_harmony": 10,
            "sport_coherence": 5,
            "palette_bonus": 5,
            "matching_bonus": 5,
            "global_harmony": 5,
            "malus_aggressive": -5,
            "max": 20
        },

        "accessories": {
            "full": 15,
            "partial": 7,
            "none": 0
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        }
    },

    "professionnel": {
        "presence_required": {
            "items": ["shirt", "pants", "footwear"],
            "score": 20
        },

        "elegance": {
            "full": 30,
            "partial": 20,
            "bad": 10
        },

        "colors": {
            "ai_harmony": 10,
            "palette_pro": 5,
            "matching_bonus": 5,
            "global_harmony": 5,
            "malus_incoherence": -5,
            "max": 20
        },

        "accessories": {
            "full": 20,
            "partial": 10,
            "none": 0
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        },

        "posture": {
            "good": 15,
            "average": 7,
            "bad": 0
        }
    },

    "traditionnel": {
        "presence_required": {
            "items": ["traditional_outfit"],
            "score": 20
        },

        "respect": {
            "full": 30,
            "partial": 20,
            "mixed": 10,
            "bad": 0
        },

        "colors": {
            "ai_harmony": 10,
            "palette": 5,
            "matching_bonus": 5,
            "global_harmony": 5,
            "malus_incoherence": -5,
            "max": 20
        },

        "accessories": {
            "full": 20,
            "partial": 10,
            "none": 0
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        },

        "posture": {
            "good": 15,
            "average": 7,
            "bad": 0
        }
    },

    "chic": {
        "presence_required": {
            "items": ["formal_outfit", "footwear"],
            "score": 20
        },

        "elegance": {
            "full": 30,
            "partial": 20,
            "bad": 10
        },

        "colors": {
            "ai_harmony": 10,
            "palette": 5,
            "matching_bonus": 5,
            "global_harmony": 5,
            "malus_incoherence": -5,
            "max": 20
        },

        "accessories": {
            "full": 20,
            "partial": 10,
            "none": 0
        },

        "cleanliness_fit": {
            "clean": 20,
            "average": 10,
            "bad": 0
        },

        "posture": {
            "good": 15,
            "average": 7,
            "bad": 0
        }
    }
}
