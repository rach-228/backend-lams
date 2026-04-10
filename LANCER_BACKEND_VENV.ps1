# Script PowerShell pour lancer le backend Django avec venv
# YOLO utilise yolo_env via wrapper script

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Lancement Backend Django avec venv" -ForegroundColor Cyan
Write-Host "(YOLO utilise yolo_env via wrapper)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Aller dans le dossier du projet
Set-Location $PSScriptRoot

# Activer venv
Write-Host "[1/4] Activation de venv..." -ForegroundColor Yellow
$venvActivate = Join-Path $PSScriptRoot "venv\Scripts\Activate.ps1"
if (Test-Path $venvActivate) {
    & $venvActivate
} else {
    Write-Host "ERREUR: venv non trouve" -ForegroundColor Red
    Write-Host "Chemin recherche: $venvActivate" -ForegroundColor Red
    exit 1
}

# Vérifier Django
Write-Host "[2/4] Verification de Django..." -ForegroundColor Yellow
try {
    python -c "import django; print('Django OK')" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Django non installe. Installation..." -ForegroundColor Yellow
        if (Test-Path "requirements.txt") {
            pip install -r requirements.txt
        } else {
            pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0 python-dotenv==1.0.0 opencv-python==4.8.1.78 numpy==1.24.3 scikit-learn==1.3.0
        }
    }
    
    # Vérifier OpenCV (nécessaire pour extraction de couleurs)
    python -c "import cv2" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "OpenCV non installe. Installation..." -ForegroundColor Yellow
        pip install opencv-python==4.8.1.78 numpy==1.24.3 scikit-learn==1.3.0
    }
} catch {
    Write-Host "ERREUR lors de la verification de Django" -ForegroundColor Red
}

# Vérifier que yolo_env existe
Write-Host "[3/4] Verification de yolo_env..." -ForegroundColor Yellow
$yoloEnvPython = Join-Path $PSScriptRoot "..\yolo_env\Scripts\python.exe"
if (Test-Path $yoloEnvPython) {
    Write-Host "yolo_env trouve: $yoloEnvPython" -ForegroundColor Green
} else {
    Write-Host "ATTENTION: yolo_env non trouve" -ForegroundColor Yellow
    Write-Host "YOLO ne fonctionnera pas sans yolo_env" -ForegroundColor Yellow
}

# Migrations
Write-Host "[4/4] Application des migrations..." -ForegroundColor Yellow
python manage.py migrate

# Lancer le serveur
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Serveur accessible sur: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "YOLO utilise: $yoloEnvPython" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

python manage.py runserver

