# 🚀 Guide de Lancement Rapide

## Architecture des Environnements

- **Backend** : Utilise `yolo_env` (dans le dossier parent) qui contient YOLO + Django
- **Frontend** : Utilise npm/node (pas d'environnement virtuel nécessaire)

---

## ⚡ Lancement Rapide

### Option 1 : Utiliser les scripts automatiques (RECOMMANDÉ)

#### Terminal 1 - Backend :
```powershell
cd C:\Users\rachc\style_evaluation
.\LANCER_BACKEND.ps1
```
OU double-cliquer sur `LANCER_BACKEND.bat`

#### Terminal 2 - Frontend :
```powershell
cd C:\Users\rachc\style_web\frontend\style-frontend
.\LANCER_FRONTEND.ps1
```
OU double-cliquer sur `LANCER_FRONTEND.bat`

---

### Option 2 : Lancement Manuel

#### Terminal 1 - Backend Django (avec yolo_env) :

```powershell
# 1. Activer yolo_env
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# 2. Aller dans le projet
cd style_evaluation

# 3. Installer Django si nécessaire (première fois)
pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0

# 4. Migrations (première fois)
python manage.py makemigrations
python manage.py migrate

# 5. Lancer le serveur
python manage.py runserver
```

**Backend accessible sur : http://127.0.0.1:8000**

#### Terminal 2 - Frontend React :

```powershell
# 1. Aller dans le dossier frontend
cd C:\Users\rachc\style_web\frontend\style-frontend

# 2. Installer les dépendances (première fois)
npm install

# 3. Lancer le serveur
npm start
```

**Frontend accessible sur : http://localhost:3000**

---

## ✅ Vérifications Prélancement

1. **PostgreSQL** : Vérifiez que PostgreSQL est lancé
2. **Base de données** : Créez la base `style_evaluation_db` si elle n'existe pas
3. **yolo_env** : Vérifiez que `yolo_env` contient YOLO (`pip list | findstr ultralytics`)
4. **Modèle YOLO** : Vérifiez que `yolo11n.pt` existe dans `style_evaluation/`

---

## 📝 Configuration Base de Données

Si la base de données n'existe pas, créez-la :

```sql
CREATE DATABASE style_evaluation_db;
```

Ou via psql :
```powershell
psql -U postgres
CREATE DATABASE style_evaluation_db;
\q
```

Les paramètres sont dans `backend/settings.py` :
- Database: `style_evaluation_db`
- User: `postgres`
- Password: `postgres`
- Host: `localhost`
- Port: `5432`

---

## 🔧 Dépannage

### "No module named 'ultralytics'"
→ YOLO n'est pas dans yolo_env. Installez-le : `pip install ultralytics`

### "No module named 'django'"
→ Django n'est pas dans yolo_env. Installez-le (voir Option 2 étape 3)

### "could not connect to server"
→ PostgreSQL n'est pas lancé. Démarrez le service PostgreSQL.

### "relation does not exist"
→ Migrations non appliquées : `python manage.py migrate`

---

## 📦 Installation Complète (Première Fois)

```powershell
# 1. Activer yolo_env
cd C:\Users\rachc
.\yolo_env\Scripts\Activate.ps1

# 2. Installer Django dans yolo_env
pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0

# 3. Vérifier YOLO
python -c "from ultralytics import YOLO; print('YOLO OK')"

# 4. Aller dans le projet
cd style_evaluation

# 5. Migrations
python manage.py makemigrations
python manage.py migrate

# 6. Créer superutilisateur (optionnel)
python manage.py createsuperuser

# 7. Lancer
python manage.py runserver
```

---

## 🌐 URLs d'Accès

- **Backend API** : http://127.0.0.1:8000/api/
- **Admin Django** : http://127.0.0.1:8000/admin/
- **Frontend** : http://localhost:3000

---

Bon développement ! 🎉




