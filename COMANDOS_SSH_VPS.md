# 🚀 COMANDOS PARA EJECUTAR EN EL VPS (SSH)

Ya estás conectado al VPS. Copia y pega estos comandos **uno por uno** en tu terminal SSH:

---

## 📍 PASO 1: Localizar los archivos

```bash
find /root -name "monitor_live.py" -o -name "run_production.py"
```

Este comando te mostrará dónde están los archivos.

---

## 📂 PASO 2: Ver contenido de la carpeta

```bash
ls -la /root/nextwave-ai/
```

Si ves una subcarpeta `NextWave_Replica`, los archivos están ahí dentro.

---

## 🔄 PASO 3: Mover archivos si están en subcarpeta

**Si los archivos están en `/root/nextwave-ai/NextWave_Replica/`:**

```bash
# Mover todos los archivos a la raíz
cd /root/nextwave-ai
mv NextWave_Replica/* .
mv NextWave_Replica/.* . 2>/dev/null
rmdir NextWave_Replica
```

**Si no hay subcarpeta, salta al Paso 4.**

---

## ✅ PASO 4: Verificar que .env existe y tiene tus credenciales

```bash
cat /root/nextwave-ai/.env
```

**Deberías ver:**
```
TELEGRAM_TOKEN=8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs
CHAT_ID=6217573462
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
```

**Si .env NO existe o está vacío, créalo:**

```bash
cat > /root/nextwave-ai/.env << 'EOF'
TELEGRAM_TOKEN=8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs
CHAT_ID=6217573462
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
EXCHANGE=okx
EOF
```

---

## 🔍 PASO 5: Verificar que data_loader.py use OKX

```bash
grep "okx" /root/nextwave-ai/data_loader.py
```

**Deberías ver:** `exchange = ccxt.okx({`

**Si ves "binance" en lugar de "okx", corrige:**

```bash
sed -i 's/binance/okx/g' /root/nextwave-ai/data_loader.py
sed -i 's/Binance/OKX/g' /root/nextwave-ai/data_loader.py
```

---

## 🚀 PASO 6: Arrancar el bot en screen (¡COMANDO FINAL!)

```bash
cd /root/nextwave-ai
source venv/bin/activate
screen -S nextwave python run_production.py
```

### Controles de Screen:

- **Salir sin detener el bot:** Presiona `Ctrl+A`, luego `D`
- **Volver a ver el bot:** `screen -r nextwave`
- **Detener el bot:** Dentro de screen presiona `Ctrl+C`

---

## ✅ Verificación Final

Una vez iniciado, deberías ver:

```
[2026-01-30 HH:MM:SS] [INFO] NEXTWAVE AI - PRODUCTION RUNNER INICIADO
📊 Par: SOL/USDT
⏱️ Timeframe: 5m
📱 Alertas Telegram: ✅ Activadas

Descargando 100 velas de SOL/USDT en 5m desde OKX...
Descarga completada. 100 registros obtenidos.
```

Y recibirás un mensaje en **Telegram** confirmando que el monitor se inició.

---

## 🆘 Si Algo Falla

### **Error: No such file or directory**
Los archivos aún no se subieron. Ejecuta desde tu máquina Windows:
```powershell
scp -r "c:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica\*" root@64.225.18.216:/root/nextwave-ai/
```

### **Error: venv/bin/activate not found**
El entorno virtual no está creado. Ejecuta:
```bash
cd /root/nextwave-ai
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### **Error 451 de Binance**
Significa que data_loader.py todavía usa Binance. Ejecuta el Paso 5 de nuevo.

---

¡Listo! Una vez que veas que descarga datos de OKX correctamente, el bot estará funcionando 24/7. 🚀
