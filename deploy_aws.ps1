# =============================================================================
#  deploy_aws.ps1 — Despliega NextWave_Replica en el VPS de AWS
#  Uso: .\deploy_aws.ps1
#  Requisito: OpenSSH instalado en Windows (viene por defecto en Win10/11)
# =============================================================================

$SERVER_IP   = "3.141.2.160"
$SERVER_USER = "ubuntu"
$KEY_FILE    = "aws-bot-key.pem"
$REMOTE_DIR  = "/home/ubuntu/NextWave_Replica"
$LOCAL_DIR   = $PSScriptRoot   # Directorio donde está este script

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   NEXTWAVE AI — DEPLOY A AWS VPS" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Servidor : $SERVER_USER@$SERVER_IP" -ForegroundColor Yellow
Write-Host "Destino  : $REMOTE_DIR" -ForegroundColor Yellow
Write-Host "Clave    : $KEY_FILE" -ForegroundColor Yellow
Write-Host ""

# --- Paso 1: Verificar que la clave PEM existe --------------------------------
if (-not (Test-Path "$LOCAL_DIR\$KEY_FILE")) {
    Write-Host "[ERROR] No se encontro el archivo de clave: $KEY_FILE" -ForegroundColor Red
    Write-Host "        Asegurate de que '$KEY_FILE' esta en el mismo directorio que este script." -ForegroundColor Red
    exit 1
}

# --- Paso 2: Crear el directorio remoto si no existe -------------------------
Write-Host "[1/3] Creando directorio remoto en el servidor..." -ForegroundColor Green
ssh -i "$LOCAL_DIR\$KEY_FILE" `
    -o StrictHostKeyChecking=no `
    "$SERVER_USER@$SERVER_IP" `
    "mkdir -p $REMOTE_DIR"

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] No se pudo conectar al servidor. Verifica IP, clave y permisos." -ForegroundColor Red
    exit 1
}
Write-Host "        Directorio listo." -ForegroundColor Gray

# --- Paso 3: Definir archivos y carpetas a copiar ----------------------------
# Copiamos explicitamente los archivos clave para evitar __pycache__, .git, venvs
$FILES_TO_COPY = @(
    "main.py",
    "run_production.py",
    "monitor_live.py",
    "data_loader.py",
    "indicators.py",
    "notifier.py",
    "backtest.py",
    "backtest_robust.py",
    "validate_telegram.py",
    "requirements.txt",
    ".env",
    "start_bot.sh",
    "setup_vps.sh"
)

Write-Host ""
Write-Host "[2/3] Copiando archivos al servidor..." -ForegroundColor Green

$success_count = 0
$error_count   = 0

foreach ($file in $FILES_TO_COPY) {
    $local_path = "$LOCAL_DIR\$file"
    if (Test-Path $local_path) {
        Write-Host "  -> $file" -ForegroundColor Gray -NoNewline
        scp -i "$LOCAL_DIR\$KEY_FILE" `
            -o StrictHostKeyChecking=no `
            "$local_path" `
            "$SERVER_USER@$SERVER_IP`:$REMOTE_DIR/$file"

        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [OK]" -ForegroundColor Green
            $success_count++
        } else {
            Write-Host "  [FALLO]" -ForegroundColor Red
            $error_count++
        }
    } else {
        Write-Host "  -> $file  [NO ENCONTRADO — omitido]" -ForegroundColor DarkYellow
    }
}

# --- Paso 4: Resumen ----------------------------------------------------------
Write-Host ""
Write-Host "[3/3] Resumen del despliegue:" -ForegroundColor Green
Write-Host "      Archivos copiados : $success_count" -ForegroundColor Green
$errorColor = if ($error_count -gt 0) { "Red" } else { "Green" }
Write-Host "      Errores           : $error_count" -ForegroundColor $errorColor
Write-Host ""

if ($error_count -eq 0) {
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "  DESPLIEGUE COMPLETADO. Conectate al servidor con:" -ForegroundColor Cyan
    Write-Host "  ssh -i $KEY_FILE $SERVER_USER@$SERVER_IP" -ForegroundColor White
    Write-Host "============================================================" -ForegroundColor Cyan
} else {
    Write-Host "[ADVERTENCIA] Algunos archivos no se copiaron. Revisa los errores." -ForegroundColor Yellow
}
