# api/ai/style_engine/rules.py

def correct_footwear(detected_classes):
    if "shoe" in detected_classes:
        # heuristique crocs
        if "pants" in detected_classes and "blazer" not in detected_classes:
            return "crocs"
    return "shoe"


def infer_accessories(detected_classes):
    inferred = []

    if "tshirt" in detected_classes or "shirt" in detected_classes:
        inferred.append("chain")

    if "pants" in detected_classes or "trousers" in detected_classes:
        inferred.append("watch")

    return inferred
