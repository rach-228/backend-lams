# Script PowerShell pour lancer le backend Django avec yolo_env

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Lancement Backend Django avec yolo_env" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activer yolo_env
Write-Host "[1/5] Activation de yolo_env..." -ForegroundColor Yellow
$yoloEnvPath = Join-Path $PSScriptRoot "..\yolo_env\Scripts\Activate.ps1"
if (Test-Path $yoloEnvPath) {
    & $yoloEnvPath
} else {
    Write-Host "ERREUR: yolo_env non trouve dans le dossier parent" -ForegroundColor Red
    Write-Host "Chemin recherche: $yoloEnvPath" -ForegroundColor Red
    exit 1
}

# Aller dans le dossier du projet
Set-Location $PSScriptRoot

# Vérifier les dépendances
Write-Host "[2/5] Verification des dependances..." -ForegroundColor Yellow
try {
    python -c "import django; print('Django OK')" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Django non installe. Installation..." -ForegroundColor Yellow
        pip install Django==5.2.8 djangorestframework==3.14.0 django-cors-headers==4.3.1 djangorestframework-simplejwt==5.3.1 psycopg2-binary==2.9.9 Pillow==10.4.0
    }
} catch {
    Write-Host "ERREUR lors de la verification de Django" -ForegroundColor Red
}

try {
    python -c "from ultralytics import YOLO; print('YOLO OK')" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERREUR: YOLO n'est pas installe dans yolo_env" -ForegroundColor Red
        Write-Host "Veuillez installer ultralytics: pip install ultralytics" -ForegroundColor Yellow
        exit 1
    }
} catch {
    Write-Host "ERREUR: YOLO non disponible" -ForegroundColor Red
    exit 1
}

# Vérifier les migrations
Write-Host "[3/5] Verification des migrations..." -ForegroundColor Yellow
$migrationCheck = python manage.py makemigrations --check 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Creation des migrations..." -ForegroundColor Yellow
    python manage.py makemigrations
}

# Appliquer les migrations
Write-Host "[4/5] Application des migrations..." -ForegroundColor Yellow
python manage.py migrate

# Lancer le serveur
Write-Host "[5/5] Lancement du serveur Django..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Serveur accessible sur: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

python manage.py runserver




