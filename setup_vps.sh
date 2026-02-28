#!/bin/bash
###############################################################################
# SCRIPT DE CONFIGURACIÓN AUTOMÁTICA PARA VPS
# Copia y pega todo este script en tu terminal SSH del VPS
###############################################################################

echo "🔍 Paso 1: Localizando archivos del bot..."
find /root -type f -name "monitor_live.py" 2>/dev/null
find /root -type f -name "run_production.py" 2>/dev/null

echo ""
echo "📂 Paso 2: Listando contenido de /root/nextwave-ai..."
ls -la /root/nextwave-ai/ 2>/dev/null || echo "⚠️ Directorio no existe o está vacío"

echo ""
echo "📂 Verificando si hay subcarpeta NextWave_Replica..."
ls -la /root/nextwave-ai/NextWave_Replica/ 2>/dev/null || echo "No hay subcarpeta NextWave_Replica"

echo ""
echo "🔄 Paso 3: Moviendo archivos a /root/nextwave-ai/ si están en subcarpeta..."
if [ -d "/root/nextwave-ai/NextWave_Replica" ]; then
    echo "✓ Encontrada subcarpeta NextWave_Replica, moviendo archivos..."
    mv /root/nextwave-ai/NextWave_Replica/* /root/nextwave-ai/
    mv /root/nextwave-ai/NextWave_Replica/.* /root/nextwave-ai/ 2>/dev/null
    rmdir /root/nextwave-ai/NextWave_Replica
    echo "✅ Archivos movidos"
else
    echo "ℹ️ No se encontró subcarpeta, archivos probablemente ya están en lugar correcto"
fi

echo ""
echo "📋 Paso 4: Verificando archivos principales..."
ls -lh /root/nextwave-ai/*.py 2>/dev/null | head -10

echo ""
echo "🔐 Paso 5: Verificando archivo .env..."
if [ -f "/root/nextwave-ai/.env" ]; then
    echo "✅ Archivo .env encontrado:"
    cat /root/nextwave-ai/.env | grep -v "^#" | grep "."
else
    echo "❌ .env NO encontrado, creándolo..."
    cat > /root/nextwave-ai/.env << 'EOF'
# NextWave AI - Configuración de Producción
TELEGRAM_TOKEN=8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs
CHAT_ID=6217573462
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
EXCHANGE=okx
EOF
    echo "✅ .env creado"
fi

echo ""
echo "📊 Paso 6: Verificando que data_loader.py use OKX..."
if [ -f "/root/nextwave-ai/data_loader.py" ]; then
    if grep -q "ccxt.okx" /root/nextwave-ai/data_loader.py; then
        echo "✅ data_loader.py usa OKX correctamente"
    else
        echo "⚠️ data_loader.py NO usa OKX, corrigiendo..."
        # Backup
        cp /root/nextwave-ai/data_loader.py /root/nextwave-ai/data_loader.py.bak
        # Reemplazar binance con okx
        sed -i 's/ccxt\.binance/ccxt.okx/g' /root/nextwave-ai/data_loader.py
        sed -i 's/Binance/OKX/g' /root/nextwave-ai/data_loader.py
        echo "✅ Corregido a OKX"
    fi
else
    echo "❌ data_loader.py no encontrado"
fi

echo ""
echo "📦 Paso 7: Listado final de archivos..."
ls -lh /root/nextwave-ai/ | grep -E "\.(py|sh|txt|env)$"

echo ""
echo "✅ CONFIGURACIÓN COMPLETADA"
echo ""
echo "🚀 Para arrancar el bot en screen, ejecuta:"
echo "   cd /root/nextwave-ai"
echo "   source venv/bin/activate"
echo "   screen -S nextwave python run_production.py"
echo ""
echo "   Luego presiona Ctrl+A seguido de D para salir sin detener"
