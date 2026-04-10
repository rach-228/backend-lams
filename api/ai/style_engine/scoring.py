# api/ai/style_engine/scoring.py

STYLE_WEIGHTS = {
    "clothes": 40,
    "accessories": 20,
    "footwear": 15,
    "fitness": 15,
    "coherence": 10
}


def score_clothes(items):
    score = 0
    essentials = ["tshirt", "shirt", "pants", "trousers", "dress"]

    for e in essentials:
        if e in items:
            score += 10

    return min(score, 40)


def score_accessories(accessories):
    return min(len(accessories) * 10, 20)


def score_footwear(items):
    if "crocs" in items:
        return 10
    if "shoe" in items or "sneaker" in items:
        return 15
    return 5


def score_fitness(items):
    if "tracksuit" in items or "short" in items:
        return 15
    return 10


def score_coherence(items):
    bad_pairs = [
        ("blazer", "crocs"),
        ("dress", "sneaker")
    ]

    for a, b in bad_pairs:
        if a in items and b in items:
            return 5

    return 10
