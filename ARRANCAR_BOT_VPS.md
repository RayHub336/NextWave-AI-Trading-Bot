# 🚀 COMANDO ÚNICO PARA ARRANCAR EL BOT EN EL VPS

## ✅ Cambios Realizados

1. **Exchange cambiado**: Binance → OKX (resuelve Error 451 en Nueva York)
2. **Archivo .env regenerado** con tus credenciales:
   - TELEGRAM_TOKEN: `8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs`
   - CHAT_ID: `6217573462`
   - SYMBOL: `SOL/USDT`

---

## 📦 PASO 1: Subir archivos actualizados al VPS

Desde tu PowerShell en Windows, ejecuta:

```powershell
scp -r "c:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica\*" root@64.225.18.216:/root/nextwave-ai/
```

---

## 🎯 PASO 2: COMANDO ÚNICO para arrancar el bot

Conéctate al VPS y ejecuta este **único comando**:

```bash
ssh root@64.225.18.216 "cd /root/nextwave-ai && source venv/bin/activate && python run_production.py"
```

### O si prefieres usar screen (recomendado para dejarlo corriendo):

```bash
ssh root@64.225.18.216
```

Una vez dentro:

```bash
chmod +x /root/nextwave-ai/start_bot.sh && screen -S nextwave /root/nextwave-ai/start_bot.sh
```

Luego presiona `Ctrl+A` seguido de `D` para salir sin detener.

---

## 🔧 ALTERNATIVA: Comandos paso a paso

Si quieres más control:

```bash
# 1. Conectar al VPS
ssh root@64.225.18.216

# 2. Navegar a la carpeta
cd /root/nextwave-ai

# 3. Activar entorno virtual
source venv/bin/activate

# 4. Verificar que .env existe
cat .env

# 5. Arrancar el bot
python run_production.py
```

---

## ✅ Verificación de Funcionamiento

Una vez iniciado, deberías ver:

```
[2026-01-30 HH:MM:SS] [INFO] NEXTWAVE AI - PRODUCTION RUNNER INICIADO
[2026-01-30 HH:MM:SS] [INFO] Configuración: SOL/USDT @ 5m

📊 Par: SOL/USDT
⏱️ Timeframe: 5m
🔄 Intervalo: 60s
📱 Alertas Telegram: ✅ Activadas

✅ Telegram notifier inicializado

Descargando 100 velas de SOL/USDT en 5m desde OKX...
Descarga completada. 100 registros obtenidos.
```

**Sin Error 451** ✅

---

## 📱 Verificación en Telegram

Deberías recibir el mensaje:

```
🚀 Monitor iniciado

📊 Par: SOL/USDT
⏱️ Timeframe: 5m
🔄 Intervalo: 60s

Esperando nuevas señales...
```

---

## 🛑 Para detener el bot

Si usaste screen:
```bash
screen -r nextwave
# Dentro: Ctrl+C
```

Si lo ejecutaste directamente:
```bash
# Presiona Ctrl+C
```

---

## ⚡ Resumen de Archivos Modificados

| Archivo | Cambio |
|---------|--------|
| `data_loader.py` | Binance → OKX |
| `.env` | Regenerado con tus credenciales |
| `start_bot.sh` | Script de inicio rápido (nuevo) |

---

## ✨ TODO LISTO

El bot está configurado para:
- ✅ Usar OKX (sin bloqueos geográficos)
- ✅ Monitorear SOL/USDT en 5m
- ✅ Enviar alertas a tu Telegram
- ✅ Auto-reiniciarse si hay errores
- ✅ Correr 24/7 en el VPS

**Ejecuta el comando del PASO 2 y listo!** 🚀
