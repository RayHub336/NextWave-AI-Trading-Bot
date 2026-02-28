#!/bin/bash

###############################################################################
# NextWave AI - Script de Despliegue Automático para VPS
# Este script automatiza la instalación y configuración del bot en un VPS
###############################################################################

set -e  # Detener ejecución si hay errores

echo "======================================================================"
echo "   NEXTWAVE AI - DESPLIEGUE AUTOMÁTICO EN VPS"
echo "======================================================================"
echo ""

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Variables
PROJECT_DIR="$HOME/nextwave-ai"
PYTHON_VERSION="3.9"

###############################################################################
# 1. ACTUALIZAR SISTEMA
###############################################################################
echo -e "${YELLOW}[1/6] Actualizando sistema operativo...${NC}"
sudo apt-get update -y
sudo apt-get upgrade -y

###############################################################################
# 2. INSTALAR DEPENDENCIAS DEL SISTEMA
###############################################################################
echo ""
echo -e "${YELLOW}[2/6] Instalando dependencias del sistema...${NC}"
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    wget \
    screen \
    htop

###############################################################################
# 3. CONFIGURAR DIRECTORIO DEL PROYECTO
###############################################################################
echo ""
echo -e "${YELLOW}[3/6] Configurando directorio del proyecto...${NC}"

# Si el directorio ya existe, hacer backup
if [ -d "$PROJECT_DIR" ]; then
    echo "⚠️  Directorio existente encontrado. Creando backup..."
    BACKUP_DIR="${PROJECT_DIR}_backup_$(date +%Y%m%d_%H%M%S)"
    mv "$PROJECT_DIR" "$BACKUP_DIR"
    echo "✅ Backup creado en: $BACKUP_DIR"
fi

# Crear directorio del proyecto
mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

echo "✅ Directorio del proyecto: $PROJECT_DIR"

###############################################################################
# 4. CONFIGURAR ENTORNO VIRTUAL DE PYTHON
###############################################################################
echo ""
echo -e "${YELLOW}[4/6] Configurando entorno virtual de Python...${NC}"

# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Actualizar pip
pip install --upgrade pip

echo "✅ Entorno virtual creado y activado"

###############################################################################
# 5. COPIAR ARCHIVOS DEL PROYECTO
###############################################################################
echo ""
echo -e "${YELLOW}[5/6] Preparando archivos del proyecto...${NC}"

# Nota: Los archivos deben ser copiados manualmente o vía git/scp
echo "📁 Los archivos del bot deben estar en: $PROJECT_DIR"
echo ""
echo "Opciones para copiar archivos:"
echo "  1. Usar SCP desde tu máquina local:"
echo "     scp -r NextWave_Replica/* usuario@vps_ip:$PROJECT_DIR/"
echo ""
echo "  2. Usar Git:"
echo "     git clone tu-repositorio.git $PROJECT_DIR"
echo ""
echo "  3. Subir archivos vía FTP/SFTP"
echo ""

# Verificar si existe requirements.txt
if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt encontrado"
else
    echo "⚠️  requirements.txt no encontrado. Asegúrate de copiar los archivos."
fi

###############################################################################
# 6. INSTALAR DEPENDENCIAS DE PYTHON
###############################################################################
echo ""
echo -e "${YELLOW}[6/6] Instalando dependencias de Python...${NC}"

# Si requirements.txt existe, instalar dependencias
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ Dependencias instaladas correctamente"
else
    echo "⚠️  Instalando dependencias manualmente..."
    pip install ccxt pandas numpy python-dotenv requests pandas_ta
fi

###############################################################################
# CONFIGURACIÓN ADICIONAL
###############################################################################
echo ""
echo "======================================================================"
echo "   CONFIGURACIÓN ADICIONAL"
echo "======================================================================"

# Verificar archivo .env
echo ""
echo "🔐 Configuración de variables de entorno:"
if [ -f ".env" ]; then
    echo "✅ Archivo .env encontrado"
else
    echo "⚠️  Archivo .env NO encontrado"
    echo ""
    echo "Crea un archivo .env con el siguiente contenido:"
    echo ""
    cat << EOF
TELEGRAM_TOKEN=tu_token_aqui
CHAT_ID=tu_chat_id_aqui
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
EOF
    echo ""
    echo "Comando para crear .env:"
    echo "  nano .env"
fi

###############################################################################
# INSTRUCCIONES DE USO
###############################################################################
echo ""
echo "======================================================================"
echo "   ✅ INSTALACIÓN COMPLETADA"
echo "======================================================================"
echo ""
echo "📋 SIGUIENTES PASOS:"
echo ""
echo "1. Si aún no lo has hecho, copia los archivos del proyecto:"
echo "   scp -r NextWave_Replica/* usuario@vps:$PROJECT_DIR/"
echo ""
echo "2. Configura el archivo .env con tus credenciales:"
echo "   nano $PROJECT_DIR/.env"
echo ""
echo "3. Valida la configuración de Telegram:"
echo "   cd $PROJECT_DIR"
echo "   source venv/bin/activate"
echo "   python validate_telegram.py"
echo ""
echo "4. Inicia el bot en modo monitor:"
echo "   python monitor_live.py"
echo ""
echo "5. Para ejecutar en segundo plano (recomendado):"
echo "   screen -S nextwave"
echo "   source venv/bin/activate"
echo "   python monitor_live.py"
echo "   # Presiona Ctrl+A luego D para salir"
echo ""
echo "6. Para volver a la sesión de screen:"
echo "   screen -r nextwave"
echo ""
echo "7. Para iniciar automáticamente al boot (opcional):"
echo "   crontab -e"
echo "   # Agregar: @reboot cd $PROJECT_DIR && source venv/bin/activate && python monitor_live.py"
echo ""
echo "======================================================================"
echo "   🚀 ¡BOT LISTO PARA PRODUCCIÓN!"
echo "======================================================================"
echo ""
echo "📊 Directorio del proyecto: $PROJECT_DIR"
echo "🐍 Python venv: $PROJECT_DIR/venv"
echo "📝 Logs: usa 'screen' o redirige a archivo con:"
echo "   python monitor_live.py >> bot.log 2>&1"
echo ""
