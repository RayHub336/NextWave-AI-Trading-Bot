#!/bin/bash

###############################################################################
# Pre-deployment Verification Script
# Verifica que todos los archivos necesarios estén presentes antes de desplegar
###############################################################################

echo "======================================================================"
echo "   VERIFICACIÓN PRE-DESPLIEGUE - NextWave AI"
echo "======================================================================"
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Contador de errores
errors=0

# Función para verificar archivos
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1 - FALTA"
        ((errors++))
    fi
}

echo "Verificando archivos del proyecto..."
echo ""

# Archivos principales
echo "📋 Archivos principales:"
check_file "monitor_live.py"
check_file "run_production.py"
check_file "notifier.py"
check_file "indicators.py"
check_file "data_loader.py"
check_file "main.py"

echo ""
echo "⚙️  Archivos de configuración:"
check_file ".env"
check_file "requirements.txt"

echo ""
echo "🚀 Archivos de despliegue:"
check_file "deploy.sh"
check_file "nextwave.service"

echo ""
echo "📖 Documentación:"
check_file "README.md"
check_file "GUIA_TELEGRAM.md"
check_file "GUIA_DESPLIEGUE_VPS.md"

echo ""
echo "======================================================================"

# Verificar contenido de .env
if [ -f ".env" ]; then
    echo ""
    echo "🔐 Verificando archivo .env..."
    
    if grep -q "TELEGRAM_TOKEN=" .env && grep -q "CHAT_ID=" .env; then
        echo -e "${GREEN}✓${NC} .env contiene las variables necesarias"
    else
        echo -e "${RED}✗${NC} .env no tiene todas las variables requeridas"
        echo "   Variables necesarias: TELEGRAM_TOKEN, CHAT_ID, SYMBOL, TIMEFRAME"
        ((errors++))
    fi
fi

# Verificar permisos de deploy.sh
if [ -f "deploy.sh" ]; then
    if [ -x "deploy.sh" ]; then
        echo -e "${GREEN}✓${NC} deploy.sh tiene permisos de ejecución"
    else
        echo -e "${YELLOW}⚠${NC} deploy.sh no es ejecutable (se puede arreglar con: chmod +x deploy.sh)"
    fi
fi

echo ""
echo "======================================================================"

if [ $errors -eq 0 ]; then
    echo -e "${GREEN}✅ VERIFICACIÓN EXITOSA${NC}"
    echo ""
    echo "Todos los archivos necesarios están presentes."
    echo "El proyecto está listo para desplegarse en el VPS."
    echo ""
    echo "Siguiente paso:"
    echo "  1. Subir archivos al VPS con SCP o Git"
    echo "  2. Ejecutar ./deploy.sh en el VPS"
    echo ""
else
    echo -e "${RED}❌ VERIFICACIÓN FALLIDA${NC}"
    echo ""
    echo "Faltan $errors archivo(s). Por favor, verifica los archivos marcados con ✗"
    echo ""
fi

echo "======================================================================"
