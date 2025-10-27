# Herd Behavior Alerter - Installation Script
# Run this script to install all dependencies

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Herd Behavior Alerter - Installation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Stop"

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check Node.js
try {
    $nodeVersion = node --version
    Write-Host "[OK] Node.js installed: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Node.js not found. Please install Node.js from https://nodejs.org/" -ForegroundColor Red
    exit 1
}

# Check Python
try {
    $pythonVersion = python --version
    Write-Host "[OK] Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python not found. Please install Python from https://www.python.org/" -ForegroundColor Red
    exit 1
}

# Check Java
try {
    $javaVersion = java -version 2>&1 | Select-String "version"
    Write-Host "[OK] Java installed: $javaVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Java not found. Please install Java from https://adoptium.net/" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
Write-Host ""

# Install Collector dependencies
Write-Host "1/4 Installing Collector dependencies..." -ForegroundColor Cyan
Set-Location -Path "collector"
if (Test-Path "package.json") {
    npm install
    if (-not (Test-Path ".env")) {
        Copy-Item ".env.example" ".env"
        Write-Host "    Created .env file" -ForegroundColor Green
    }
    Write-Host "    [OK] Collector dependencies installed" -ForegroundColor Green
} else {
    Write-Host "    [ERROR] package.json not found in collector/" -ForegroundColor Red
}
Set-Location -Path ".."

Write-Host ""

# Install Stream Processor dependencies
Write-Host "2/4 Installing Stream Processor dependencies..." -ForegroundColor Cyan
Set-Location -Path "stream_processor"
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    if (-not (Test-Path ".env")) {
        Copy-Item ".env.example" ".env"
        Write-Host "    Created .env file" -ForegroundColor Green
    }
    Write-Host "    [OK] Stream Processor dependencies installed" -ForegroundColor Green
} else {
    Write-Host "    [ERROR] requirements.txt not found in stream_processor/" -ForegroundColor Red
}
Set-Location -Path ".."

Write-Host ""

# Install Backend dependencies
Write-Host "3/4 Installing Backend dependencies..." -ForegroundColor Cyan
Set-Location -Path "backend"
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    if (-not (Test-Path ".env")) {
        Copy-Item ".env.example" ".env"
        Write-Host "    Created .env file" -ForegroundColor Green
    }
    Write-Host "    [OK] Backend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "    [ERROR] requirements.txt not found in backend/" -ForegroundColor Red
}
Set-Location -Path ".."

Write-Host ""

# Install Frontend dependencies
Write-Host "4/4 Installing Frontend dependencies..." -ForegroundColor Cyan
Set-Location -Path "frontend\herd-dashboard"
if (Test-Path "package.json") {
    npm install
    Write-Host "    [OK] Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "    [ERROR] package.json not found in frontend/herd-dashboard/" -ForegroundColor Red
}
Set-Location -Path "..\..\"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Download and setup Kafka (see kafka_setup/setup_instructions.md)" -ForegroundColor White
Write-Host "2. Read QUICKSTART.md for running the system" -ForegroundColor White
Write-Host "3. Read RUN_ORDER.md for detailed startup instructions" -ForegroundColor White
Write-Host ""

Write-Host "Quick start:" -ForegroundColor Yellow
Write-Host "  1. Start Kafka (Zookeeper + Broker)" -ForegroundColor White
Write-Host "  2. Create topics" -ForegroundColor White
Write-Host "  3. Run: cd collector && npm start" -ForegroundColor White
Write-Host "  4. Run: cd stream_processor && faust -A faust_app worker -l info" -ForegroundColor White
Write-Host "  5. Run: cd backend && uvicorn app.main:app --reload" -ForegroundColor White
Write-Host "  6. Run: cd frontend\herd-dashboard && npm start" -ForegroundColor White
Write-Host ""

Write-Host "For help, see README.md or SETUP_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
