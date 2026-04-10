@echo off
echo ========================================
echo Lancement Backend Django avec yolo_env
echo ========================================
echo.

REM Activer yolo_env
echo [1/5] Activation de yolo_env...
call ..\yolo_env\Scripts\activate.bat

REM Aller dans le dossier du projet
cd /d "%~dp0"

REM Vérifier les dépendances
echo [2/5] Verification des dependances...
python -c "import django; print('Django OK')" 2>nul || (
    echo ERREUR: Django n'est pas installe dans yolo_env
    echo Installation de Django...
    pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0
)

python -c "from ultralytics import YOLO; print('YOLO OK')" 2>nul || (
    echo ERREUR: YOLO n'est pas installe dans yolo_env
    echo Veuillez installer ultralytics: pip install ultralytics
    pause
    exit /b 1
)

REM Vérifier les migrations
echo [3/5] Verification des migrations...
python manage.py makemigrations --check >nul 2>&1
if errorlevel 1 (
    echo Creation des migrations...
    python manage.py makemigrations
)

REM Appliquer les migrations
echo [4/5] Application des migrations...
python manage.py migrate

REM Lancer le serveur
echo [5/5] Lancement du serveur Django...
echo.
echo ========================================
echo Serveur accessible sur: http://127.0.0.1:8000
echo ========================================
echo.
python manage.py runserver

pause




