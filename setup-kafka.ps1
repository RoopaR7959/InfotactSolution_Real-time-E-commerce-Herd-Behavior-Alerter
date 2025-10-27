# Kafka Setup Script for Windows
# Run this as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Kafka Setup for Herd Alerter" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Kafka already exists
if (Test-Path "C:\kafka") {
    Write-Host "[INFO] Kafka directory already exists at C:\kafka" -ForegroundColor Yellow
    Write-Host "Do you want to continue anyway? (Y/N)" -ForegroundColor Yellow
    $response = Read-Host
    if ($response -ne "Y" -and $response -ne "y") {
        Write-Host "Setup cancelled." -ForegroundColor Red
        exit
    }
}

Write-Host ""
Write-Host "Step 1: Checking prerequisites..." -ForegroundColor Yellow

# Check Java
try {
    $javaVersion = java -version 2>&1 | Select-String "version"
    Write-Host "[OK] Java is installed: $javaVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Java not found!" -ForegroundColor Red
    Write-Host "Please install Java from: https://adoptium.net/" -ForegroundColor Yellow
    Write-Host "After installing Java, run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 2: Downloading Kafka..." -ForegroundColor Yellow
Write-Host "This may take a few minutes depending on your internet speed." -ForegroundColor Cyan

$kafkaVersion = "3.6.0"
$scalaVersion = "2.13"
$kafkaUrl = "https://downloads.apache.org/kafka/$kafkaVersion/kafka_$scalaVersion-$kafkaVersion.tgz"
$downloadPath = "$env:TEMP\kafka.tgz"

try {
    Write-Host "Downloading from: $kafkaUrl" -ForegroundColor Cyan
    Invoke-WebRequest -Uri $kafkaUrl -OutFile $downloadPath -UseBasicParsing
    Write-Host "[OK] Download complete!" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Failed to download Kafka" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please download manually from:" -ForegroundColor Yellow
    Write-Host "https://kafka.apache.org/downloads" -ForegroundColor Cyan
    exit 1
}

Write-Host ""
Write-Host "Step 3: Extracting Kafka..." -ForegroundColor Yellow
Write-Host "NOTE: You need 7-Zip or WinRAR to extract .tgz files" -ForegroundColor Cyan
Write-Host ""
Write-Host "Please extract the downloaded file manually:" -ForegroundColor Yellow
Write-Host "1. Download 7-Zip from: https://www.7-zip.org/" -ForegroundColor Cyan
Write-Host "2. Right-click: $downloadPath" -ForegroundColor Cyan
Write-Host "3. Select: 7-Zip -> Extract Here (do this TWICE)" -ForegroundColor Cyan
Write-Host "4. Move the kafka_$scalaVersion-$kafkaVersion folder to C:\" -ForegroundColor Cyan
Write-Host "5. Rename it to 'kafka'" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key after you've extracted Kafka to C:\kafka..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Verify extraction
if (-not (Test-Path "C:\kafka")) {
    Write-Host "[ERROR] C:\kafka not found!" -ForegroundColor Red
    Write-Host "Please make sure you've extracted Kafka to C:\kafka" -ForegroundColor Yellow
    exit 1
}

Write-Host "[OK] Kafka directory found!" -ForegroundColor Green

Write-Host ""
Write-Host "Step 4: Configuring Kafka..." -ForegroundColor Yellow

# Update server.properties
$serverPropsPath = "C:\kafka\config\server.properties"
if (Test-Path $serverPropsPath) {
    $content = Get-Content $serverPropsPath
    $content = $content -replace 'log.dirs=/tmp/kafka-logs', 'log.dirs=C:/kafka/kafka-logs'
    $content | Set-Content $serverPropsPath
    Write-Host "[OK] Updated server.properties" -ForegroundColor Green
} else {
    Write-Host "[WARNING] server.properties not found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Kafka Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Open VS Code in your project" -ForegroundColor White
Write-Host "2. Open Terminal 1 and run:" -ForegroundColor White
Write-Host "   cd C:\kafka" -ForegroundColor Cyan
Write-Host "   .\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Open Terminal 2 and run:" -ForegroundColor White
Write-Host "   cd C:\kafka" -ForegroundColor Cyan
Write-Host "   .\bin\windows\kafka-server-start.bat .\config\server.properties" -ForegroundColor Cyan
Write-Host ""
Write-Host "For complete instructions, see RUN_ORDER.md" -ForegroundColor Yellow
Write-Host ""
