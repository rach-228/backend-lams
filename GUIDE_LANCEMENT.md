# Guide de Lancement - Look At My Style

## 📋 Architecture des Environnements

Vous avez **deux environnements Python** :
1. **`venv`** - Environnement pour le backend Django
2. **`yolo_env`** - Environnement pour l'IA YOLO (situé dans le dossier parent)

## ⚠️ Problème Actuel

Le backend Django a besoin de YOLO, mais YOLO est dans un autre environnement. 

## ✅ Solution Recommandée : Utiliser UN SEUL Environnement

### Option 1 : Utiliser yolo_env comme environnement principal (RECOMMANDÉ)

Puisque YOLO nécessite beaucoup de dépendances (torch, ultralytics, etc.), il est plus simple d'utiliser `yolo_env` comme environnement principal et d'y installer Django.

#### Étape 1 : Activer yolo_env
```powershell
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1
```

#### Étape 2 : Installer les dépendances Django dans yolo_env
```powershell
cd style_evaluation
pip install Django==5.2.8
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.3.1
pip install djangorestframework-simplejwt==5.3.1
pip install psycopg2-binary==2.9.9
pip install Pillow==10.4.0
pip install python-dotenv==1.0.0
```

#### Étape 3 : Vérifier que YOLO est installé dans yolo_env
```powershell
python -c "from ultralytics import YOLO; print('YOLO OK')"
```

#### Étape 4 : Créer les migrations et lancer le serveur
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

---

### Option 2 : Fusionner les deux environnements

Si vous préférez créer un nouvel environnement avec toutes les dépendances :

#### Étape 1 : Créer un nouvel environnement
```powershell
cd C:\Users\rachc\style_evaluation
python -m venv venv_complete
.\venv_complete\Scripts\Activate.ps1
```

#### Étape 2 : Installer TOUTES les dépendances
```powershell
# Backend Django
pip install Django==5.2.8
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.3.1
pip install djangorestframework-simplejwt==5.3.1
pip install psycopg2-binary==2.9.9
pip install Pillow==10.4.0

# YOLO & IA
pip install ultralytics
pip install torch torchvision
pip install opencv-python
pip install numpy
pip install scikit-learn

# Utils
pip install python-dotenv==1.0.0
```

#### Étape 3 : Lancer le serveur
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

---

## 🚀 Lancement Rapide (Solution Recommandée)

### Terminal 1 : Backend Django (avec yolo_env activé)

```powershell
# 1. Activer yolo_env
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# 2. Aller dans le dossier du projet
cd style_evaluation

# 3. Vérifier que toutes les dépendances sont installées
pip list | Select-String "Django|ultralytics|torch"

# 4. Créer les migrations (première fois seulement)
python manage.py makemigrations
python manage.py migrate

# 5. Créer un superutilisateur (optionnel)
python manage.py createsuperuser

# 6. Lancer le serveur Django
python manage.py runserver
```

Le serveur backend sera accessible sur : **http://127.0.0.1:8000**

---

### Terminal 2 : Frontend React

```powershell
# 1. Aller dans le dossier frontend
cd C:\Users\rachc\style_web\frontend\style-frontend

# 2. Installer les dépendances (première fois seulement)
npm install

# 3. Lancer le serveur de développement
npm start
```

Le frontend sera accessible sur : **http://localhost:3000**

---

## 🔍 Vérification des Dépendances

### Vérifier que YOLO fonctionne dans yolo_env
```powershell
.\yolo_env\Scripts\Activate.ps1
python -c "from ultralytics import YOLO; import torch; print('YOLO:', YOLO); print('Torch:', torch.__version__)"
```

### Vérifier que Django fonctionne
```powershell
python -c "import django; print('Django:', django.get_version())"
```

### Vérifier que le modèle YOLO existe
```powershell
cd style_evaluation
Test-Path yolo11n.pt  # Doit retourner True
```

---

## 📝 Notes Importantes

1. **Base de données PostgreSQL** : Assurez-vous que PostgreSQL est lancé et que la base `style_evaluation_db` existe.

2. **Email pour OTP** : Les paramètres email sont dans `backend/settings.py`. Vérifiez que le mot de passe d'application Gmail est correct.

3. **CORS** : Le backend est configuré pour accepter les requêtes depuis `http://localhost:3000`.

4. **Média** : Les photos uploadées seront sauvegardées dans `style_evaluation/media/photos/`.

---

## 🐛 Dépannage

### Erreur : "No module named 'ultralytics'"
→ YOLO n'est pas installé dans l'environnement actif. Utilisez yolo_env ou installez ultralytics.

### Erreur : "No module named 'django'"
→ Django n'est pas installé. Installez-le avec pip.

### Erreur : "could not connect to server: Connection refused"
→ PostgreSQL n'est pas lancé. Démarrez le service PostgreSQL.

### Erreur : "relation does not exist"
→ Les migrations n'ont pas été appliquées. Exécutez `python manage.py migrate`.

---

## 📦 Installation Complète (Première Fois)

Si vous partez de zéro dans yolo_env :

```powershell
# Activer yolo_env
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# Aller dans le projet
cd style_evaluation

# Installer toutes les dépendances backend
pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0 python-dotenv==1.0.0

# Vérifier que YOLO est déjà installé (devrait être le cas)
python -c "from ultralytics import YOLO; print('YOLO OK')"

# Créer les migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Lancer le serveur
python manage.py runserver
```




