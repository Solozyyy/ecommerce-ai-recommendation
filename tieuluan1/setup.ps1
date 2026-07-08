$ErrorActionPreference = "Stop"

Write-Host "Creating directories..."
New-Item -ItemType Directory -Force -Path "services" | Out-Null
New-Item -ItemType Directory -Force -Path "gateway" | Out-Null

Write-Host "Setting up python virtual environment..."
python -m venv venv
.\venv\Scripts\activate
pip install django fastapi uvicorn

$services = @("user-service", "product-service", "cart-service", "order-service", "payment-service", "shipping-service")

foreach ($svc in $services) {
    Write-Host "Scaffolding $svc..."
    $svcPath = "services\$svc"
    New-Item -ItemType Directory -Force -Path $svcPath | Out-Null
    $projName = $svc.Replace("-", "_")
    
    # Run django-admin startproject inside the folder
    django-admin startproject $projName $svcPath
}

Write-Host "Scaffolding ai-service..."
New-Item -ItemType Directory -Force -Path "services\ai-service" | Out-Null
New-Item -ItemType File -Force -Path "services\ai-service\main.py" | Out-Null
Set-Content -Path "services\ai-service\main.py" -Value @"
from fastapi import FastAPI

app = FastAPI(title='AI Service')

@app.get('/api/ai/health')
def health_check():
    return {'status': 'ok', 'version': '1.0.0', 'models_loaded': False}
"@

Write-Host "Creating simple nginx.conf..."
Set-Content -Path "gateway\nginx.conf" -Value @"
worker_processes 1;

events { worker_connections 1024; }

http {
    sendfile on;

    server {
        listen 80;

        location /api/ {
            return 200 'API Gateway is running';
        }
    }
}
"@

Write-Host "Setup completed successfully."
