# api/ai/style_engine/profiles.py

STYLE_PROFILES = {
    "streetwear": {
        "preferred_items": ["tshirt", "pants", "shoe", "sneaker"],
        "accessories": ["watch", "chain", "cap"],
        "formal_level": 0.2
    },
    "casual_influencer": {
        "preferred_items": ["tshirt", "pants", "crocs", "shoe"],
        "accessories": ["watch", "chain"],
        "formal_level": 0.3
    },
    "fitness": {
        "preferred_items": ["tracksuit", "short", "sneaker"],
        "accessories": ["watch"],
        "formal_level": 0.1
    },
    "classy": {
        "preferred_items": ["shirt", "trousers", "shoe", "blazer"],
        "accessories": ["watch", "belt"],
        "formal_level": 0.9
    }
}
