@echo off
echo ========================================
echo Lancement Backend Django avec venv
echo (YOLO utilise yolo_env via wrapper)
echo ========================================
echo.

REM Aller dans le dossier du projet
cd /d "%~dp0"

REM Activer venv
echo [1/4] Activation de venv...
call venv\Scripts\activate.bat

REM Vérifier Django
echo [2/4] Verification de Django...
python -c "import django; print('Django OK')" 2>nul || (
    echo ERREUR: Django n'est pas installe dans venv
    echo Installation des dependances...
    if exist "requirements.txt" (
        pip install -r requirements.txt
    ) else (
        pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0 python-dotenv==1.0.0 opencv-python==4.8.1.78 numpy==1.24.3 scikit-learn==1.3.0
    )
)

REM Verifier OpenCV
python -c "import cv2" 2>nul || (
    echo Installation de OpenCV...
    pip install opencv-python==4.8.1.78 numpy==1.24.3 scikit-learn==1.3.0
)

REM Vérifier que yolo_env existe
echo [3/4] Verification de yolo_env...
if not exist "..\yolo_env\Scripts\python.exe" (
    echo ATTENTION: yolo_env non trouve dans le dossier parent
    echo YOLO ne fonctionnera pas sans yolo_env
)

REM Migrations
echo [4/4] Application des migrations...
python manage.py migrate --run-syncdb

REM Lancer le serveur
echo.
echo ========================================
echo Serveur accessible sur: http://127.0.0.1:8000
echo YOLO utilise: ..\yolo_env\Scripts\python.exe
echo ========================================
echo.
python manage.py runserver

pause

