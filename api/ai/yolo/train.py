import os
from ultralytics import YOLO

def main():
    # Localisation du dataset et du fichier de config
    base_dir = "C:/Users/rachc/style_evaluation"
    yaml_path = os.path.join(base_dir, "api", "ai", "yolo", "data.yaml")  # Utiliser data.yaml (29 classes)
    print(f"📁 YAML path: {yaml_path}")
    print(f"📁 File exists: {os.path.exists(yaml_path)}")

    # Charger YOLO11 pré-entraîné
    print("🔄 Chargement du modèle YOLO11...")
    model = YOLO("yolo11n.pt")  # version nano plus légère = facile Windows

    # Lancer l'entraînement
    print("🚀 Démarrage de l'entraînement YOLO11...")
    results = model.train(
        data=yaml_path,
        epochs=50,
        imgsz=640,
        batch=8,
        workers=0,   # Windows fixe
        device="cpu",  # pas de GPU
        optimizer="Adam",
        name="yolo11_fashionpedia",
        project=base_dir + "/runs"
    )

    # Sauvegarde automatique
    output_dir = os.path.join(base_dir, "api", "ai", "yolo", "models")
    os.makedirs(output_dir, exist_ok=True)

    last_model = os.path.join(base_dir, "runs", "detect", "yolo11_fashionpedia", "weights", "best.pt")

    if os.path.exists(last_model):
        dest = os.path.join(output_dir, "fashionpedia_detector.pt")
        os.replace(last_model, dest)
        print(f"✅ Modèle sauvegardé : {dest}")
    else:
        print("❌ Erreur : modèle non trouvé après entraînement")

    print("🎉 Entraînement terminé !")

if __name__ == "__main__":
    main()
