# Installation des Dépendances dans venv

## 📦 Dépendances Nécessaires

Le backend Django dans `venv` a besoin de :
1. **Django et dépendances** (backend)
2. **OpenCV, NumPy, scikit-learn** (pour l'extraction de couleurs et traitement d'images)

**Note** : YOLO (ultralytics, torch) reste dans `yolo_env` et est appelé via wrapper script.

---

## 🚀 Installation

### Option 1 : Utiliser requirements.txt (RECOMMANDÉ)

```powershell
# Activer venv
cd C:\Users\rachc\style_evaluation
.\venv\Scripts\Activate.ps1

# Installer toutes les dépendances
pip install -r requirements.txt
```

### Option 2 : Installation manuelle

```powershell
# Activer venv
cd C:\Users\rachc\style_evaluation
.\venv\Scripts\Activate.ps1

# Backend Django
pip install Django==5.2.8
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.3.1
pip install djangorestframework-simplejwt==5.3.1
pip install psycopg2-binary==2.9.9
pip install Pillow==10.4.0
pip install python-dotenv==1.0.0

# Dépendances IA légères (pour extraction de couleurs)
pip install opencv-python==4.8.1.78
pip install numpy==1.24.3
pip install scikit-learn==1.3.0
```

---

## ✅ Vérification

```powershell
# Vérifier que cv2 est installé
python -c "import cv2; print('OpenCV version:', cv2.__version__)"

# Vérifier numpy
python -c "import numpy; print('NumPy version:', numpy.__version__)"

# Vérifier scikit-learn
python -c "import sklearn; print('scikit-learn version:', sklearn.__version__)"

# Vérifier Django
python -c "import django; print('Django version:', django.get_version())"

# Vérifier que YOLO n'est PAS dans venv (normal)
python -c "from ultralytics import YOLO" 2>&1
# Doit afficher "No module named 'ultralytics'" - C'EST NORMAL
```

---

## 📝 Pourquoi ces dépendances dans venv ?

- **OpenCV (cv2)** : Nécessaire pour l'extraction de couleurs depuis les images
- **NumPy** : Nécessaire pour OpenCV et traitement d'images
- **scikit-learn** : Nécessaire pour KMeans (clustering de couleurs)

Ces dépendances sont **légères** comparées à torch/ultralytics, donc pas de problème à les installer dans venv.

**YOLO reste dans yolo_env** car torch est très lourd (~2-3 GB) et est appelé via wrapper script.

---

## 🔄 Résumé de la Séparation

### Dans venv (Django) :
✅ Django, DRF, PostgreSQL  
✅ OpenCV, NumPy, scikit-learn (traitement d'images)  
❌ YOLO, torch, ultralytics (appelés via wrapper)

### Dans yolo_env :
✅ YOLO (ultralytics, torch, torchvision)  
✅ OpenCV, NumPy, scikit-learn (déjà installés)

---

## 🐛 Dépannage

### "No module named 'cv2'"
→ Installez OpenCV : `pip install opencv-python`

### "No module named 'numpy'"
→ Installez NumPy : `pip install numpy`

### "No module named 'sklearn'"
→ Installez scikit-learn : `pip install scikit-learn`

### Erreur d'installation OpenCV
→ Essayez : `pip install opencv-python-headless` (version sans GUI)




