# Guide : Utiliser les Deux Environnements Séparément

## Architecture

- **`venv`** (dans `style_evaluation/`) : Backend Django
- **`yolo_env`** (dans le dossier parent) : YOLO & IA

Le backend Django utilise YOLO via un wrapper script qui s'exécute dans `yolo_env`.

---

## 📋 Prérequis

1. **venv** : Contient Django et toutes les dépendances backend
2. **yolo_env** : Contient YOLO (ultralytics, torch, etc.)
3. Les deux environnements doivent être installés séparément

---

## 🚀 Installation des Environnements

### 1. Installation dans venv (Backend Django)

```powershell
# Activer venv
cd C:\Users\rachc\style_evaluation
.\venv\Scripts\Activate.ps1

# Installer Django et dépendances
# Option 1: Utiliser requirements.txt (recommandé)
pip install -r requirements.txt

# Option 2: Installation manuelle
pip install Django==5.2.8
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.3.1
pip install djangorestframework-simplejwt==5.3.1
pip install psycopg2-binary==2.9.9
pip install Pillow==10.4.0
pip install python-dotenv==1.0.0

# Dépendances IA légères (nécessaires pour extraction de couleurs)
pip install opencv-python==4.8.1.78
pip install numpy==1.24.3
pip install scikit-learn==1.3.0

# NE PAS installer ultralytics ou torch ici (ils sont dans yolo_env)
```

### 2. Vérifier yolo_env (YOLO)

```powershell
# Activer yolo_env
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# Vérifier que YOLO est installé
python -c "from ultralytics import YOLO; print('YOLO OK')"

# Vérifier torch
python -c "import torch; print('Torch version:', torch.__version__)"
```

---

## 🎯 Comment Ça Fonctionne

Le système utilise `YOLODetector` qui :
1. Détecte automatiquement si YOLO est disponible dans l'environnement actuel
2. Si non, appelle `yolo_wrapper.py` via subprocess en utilisant `yolo_env\Scripts\python.exe`
3. `yolo_wrapper.py` s'exécute dans `yolo_env` et retourne les résultats en JSON

**Fichiers clés :**
- `api/ai/yolo/yolo_detector.py` : Classe principale (modifiée pour supporter les deux modes)
- `api/ai/yolo/yolo_wrapper.py` : Script qui s'exécute dans yolo_env

---

## 🚀 Lancement avec les Deux Environnements

### Terminal 1 : Backend Django (venv)

```powershell
# 1. Activer venv
cd C:\Users\rachc\style_evaluation
.\venv\Scripts\Activate.ps1

# 2. Vérifier que Django est installé
python -c "import django; print('Django:', django.get_version())"

# 3. Vérifier que YOLO n'est PAS dans venv (normal)
python -c "from ultralytics import YOLO" 2>&1
# Doit retourner une erreur "No module named 'ultralytics'" - C'EST NORMAL

# 4. Créer les migrations (première fois)
python manage.py makemigrations
python manage.py migrate

# 5. Lancer le serveur Django
python manage.py runserver
```

**Backend accessible sur : http://127.0.0.1:8000**

### Terminal 2 : Frontend React (npm)

```powershell
cd C:\Users\rachc\style_web\frontend\style-frontend
npm install  # Première fois seulement
npm start
```

**Frontend accessible sur : http://localhost:3000**

---

## ✅ Vérification du Fonctionnement

### Test 1 : Vérifier que venv fonctionne (sans YOLO)

```powershell
cd C:\Users\rachc\style_evaluation
.\venv\Scripts\Activate.ps1

# Django doit fonctionner
python -c "import django; print('Django OK')"

# YOLO ne doit PAS être disponible (normal)
python -c "from ultralytics import YOLO" 2>&1 | Select-String "No module"
# Doit afficher "No module named 'ultralytics'"
```

### Test 2 : Vérifier que yolo_env fonctionne (avec YOLO)

```powershell
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# YOLO doit fonctionner
python -c "from ultralytics import YOLO; print('YOLO OK')"

# Test du wrapper script
cd C:\Users\rachc\style_evaluation
python api\ai\yolo\yolo_wrapper.py C:\Users\rachc\style_evaluation\ma_photo.jpg
# Doit retourner du JSON avec les détections
```

### Test 3 : Test complet depuis Django

Quand vous uploaderez une photo depuis l'interface :
1. Django (venv) reçoit la photo
2. Django appelle `YOLODetector.detect()`
3. `YOLODetector` détecte que YOLO n'est pas dans venv
4. Il appelle `yolo_env\Scripts\python.exe yolo_wrapper.py <image_path>`
5. `yolo_wrapper.py` s'exécute dans yolo_env et fait la détection
6. Les résultats sont retournés en JSON à Django
7. Django continue le traitement (style, scores, etc.)

---

## 🔧 Dépannage

### Erreur : "yolo_env not found"
→ Vérifiez que `yolo_env` existe dans `C:\Users\rachc\yolo_env`

### Erreur : "Python executable not found in yolo_env"
→ Vérifiez que `yolo_env\Scripts\python.exe` existe

### Erreur : "yolo_wrapper.py not found"
→ Vérifiez que le fichier existe dans `api/ai/yolo/yolo_wrapper.py`

### YOLO ne détecte rien
→ Testez d'abord `yolo_wrapper.py` directement depuis yolo_env pour isoler le problème

### Timeout lors de la détection
→ YOLO peut prendre du temps au premier lancement. Le timeout est de 30 secondes.

---

## 📝 Avantages de cette Approche

✅ **Séparation claire** : Django et YOLO dans des environnements séparés  
✅ **Pas de conflit** : Les dépendances lourdes de YOLO (torch) ne polluent pas venv  
✅ **Flexibilité** : Vous pouvez mettre à jour YOLO indépendamment de Django  
✅ **Compatibilité** : Fonctionne même si YOLO est dans l'environnement actuel (fallback automatique)

---

## 🔄 Fallback Automatique

Le `YOLODetector` a deux modes :
1. **Mode externe** (par défaut) : Utilise yolo_env via subprocess
2. **Mode direct** : Si YOLO est disponible dans l'environnement actuel, l'utilise directement

Le mode est détecté automatiquement au runtime.

---

## 📦 Résumé des Commandes

```powershell
# BACKEND (venv)
cd style_evaluation
.\venv\Scripts\Activate.ps1
python manage.py runserver

# FRONTEND (npm)
cd style_web\frontend\style-frontend
npm start

# TEST YOLO (yolo_env)
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1
cd style_evaluation
python api\ai\yolo\yolo_wrapper.py ma_photo.jpg
```

---

Bon développement ! 🎉

