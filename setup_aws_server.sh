#!/bin/bash
# =============================================================================
#  setup_aws_server.sh — Configura el entorno Python en el VPS de AWS
#  Copia y pega estos comandos dentro del servidor tras conectarte por SSH.
#  O ejecuta el bloque completo con:
#    bash setup_aws_server.sh
# =============================================================================

set -e   # Detener en el primer error

echo "============================================================"
echo "   NEXTWAVE AI — CONFIGURACION DEL SERVIDOR AWS"
echo "============================================================"

# --- 1. Actualizar el sistema -------------------------------------------------
echo ""
echo "[1/5] Actualizando el sistema..."
sudo apt update -y && sudo apt upgrade -y

# --- 2. Instalar Python 3, pip y herramientas base ----------------------------
echo ""
echo "[2/5] Instalando Python 3, pip y dependencias del sistema..."
sudo apt install -y python3 python3-pip python3-venv git curl

# Verificar versiones instaladas
python3 --version
pip3 --version

# --- 3. Crear entorno virtual (recomendado para produccion) -------------------
echo ""
echo "[3/5] Creando entorno virtual en ~/NextWave_Replica/.venv ..."
cd ~/NextWave_Replica
python3 -m venv .venv
source .venv/bin/activate

# --- 4. Instalar dependencias del proyecto ------------------------------------
echo ""
echo "[4/5] Instalando dependencias desde requirements.txt..."
pip install --upgrade pip
pip install -r requirements.txt

# --- 5. Verificacion final ----------------------------------------------------
echo ""
echo "[5/5] Verificando instalacion de paquetes clave..."
python3 -c "import ccxt; print('ccxt OK:', ccxt.__version__)"
python3 -c "import pandas; print('pandas OK:', pandas.__version__)"
python3 -c "import requests; print('requests OK:', requests.__version__)"
python3 -c "from dotenv import load_dotenv; print('python-dotenv OK')"

echo ""
echo "============================================================"
echo "  SERVIDOR LISTO. Para iniciar el bot ejecuta:"
echo "    cd ~/NextWave_Replica"
echo "    source .venv/bin/activate"
echo "    nohup python3 run_production.py > bot.log 2>&1 &"
echo ""
echo "  Para ver los logs en tiempo real:"
echo "    tail -f ~/NextWave_Replica/bot.log"
echo "============================================================"
