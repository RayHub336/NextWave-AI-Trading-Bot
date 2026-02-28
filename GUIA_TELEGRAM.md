# 🤖 NextWave AI - Guía de Configuración de Telegram

## ✅ Estado Actual

Tu bot de Telegram está **casi listo**. La validación mostró:

- ✅ **Token válido**: `@MiNextWave_bot`
- ⚠️ **Falta un paso**: Necesitas enviar un mensaje al bot

---

## 🚀 Configuración en 3 Pasos

### **Paso 1: Iniciar conversación con tu bot** (REQUERIDO)

1. Abre Telegram en tu teléfono o computadora
2. Busca tu bot: **@MiNextWave_bot**
3. Haz clic en "START" o envía cualquier mensaje como: `/start`

> **¿Por qué?** Telegram no permite que los bots envíen mensajes a usuarios hasta que el usuario inicie la conversación primero.

### **Paso 2: Validar la configuración**

Después de enviar el mensaje al bot, ejecuta:

```bash
python validate_telegram.py
```

Deberías ver:
- ✅ TOKEN VÁLIDO
- ✅ CHAT ID VÁLIDO
- ✅ MENSAJE ENVIADO EXITOSAMENTE

### **Paso 3: Probar el sistema de alertas**

Ejecuta el notificador de prueba:

```bash
python notifier.py
```

Deberías recibir 4 mensajes en Telegram:
1. Conexión exitosa
2. Señal LONG de prueba (SOL/USDT)
3. Señal SHORT de prueba
4. Resumen de análisis

---

## 📱 Uso del Monitor en Tiempo Real

### **Iniciar el monitor**

```bash
# Monitor con alertas de Telegram (recomendado)
python monitor_live.py

# Monitor sin alertas (solo consola)
python monitor_live.py --no-alerts

# Personalizar símbolo e intervalo
python monitor_live.py --symbol BTC/USDT --interval 30
```

### **¿Qué hace el monitor?**

- 🔄 Descarga datos cada 60 segundos (configurable)
- 📊 Calcula señales NextWave en tiempo real
- 🚨 Detecta nuevas señales LONG/SHORT
- 📱 Envía alertas automáticas a Telegram
- 💾 No requiere reinicio, corre 24/7

---

## 📁 Archivos Creados

| Archivo | Descripción |
|---------|-------------|
| `notifier.py` | Cliente de Telegram Bot API |
| `monitor_live.py` | Monitor en tiempo real con alertas |
| `validate_telegram.py` | Validador de configuración |
| `.env` | Credenciales (TELEGRAM_TOKEN, CHAT_ID) |

---

## 🔧 Comandos Útiles

### **Validar configuración**
```bash
python validate_telegram.py
```

### **Probar notificador**
```bash
python notifier.py
```

### **Ver señales históricas**
```bash
python main.py --symbol SOL/USDT --timeframe 5m
```

### **Monitorear en tiempo real**
```bash
python monitor_live.py
```

---

## 📋 Configuración Actual (.env)

Tu archivo `.env` contiene:

```env
TELEGRAM_TOKEN=8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs
CHAT_ID=6217573462
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
```

---

## 🎯 Próximos Pasos

1. **AHORA**: Ve a Telegram y envía `/start` a **@MiNextWave_bot**
2. **DESPUÉS**: Ejecuta `python validate_telegram.py` para confirmar
3. **FINALMENTE**: Inicia el monitor con `python monitor_live.py`

---

## ❓ Preguntas Frecuentes

### ¿Cómo obtener mi CHAT_ID si lo perdí?

1. Envía un mensaje a **@userinfobot** en Telegram
2. Te responderá con tu ID

### ¿Puedo monitorear múltiples pares?

Sí, puedes ejecutar múltiples instancias:

```bash
# Terminal 1
python monitor_live.py --symbol SOL/USDT

# Terminal 2  
python monitor_live.py --symbol BTC/USDT

# Terminal 3
python monitor_live.py --symbol ETH/USDT
```

### ¿Cómo cambiar el intervalo de comprobación?

```bash
# Comprobar cada 30 segundos
python monitor_live.py --interval 30

# Comprobar cada 2 minutos (120 segundos)
python monitor_live.py --interval 120
```

### ¿El monitor corre en segundo plano?

Por defecto no. Para ejecutarlo en segundo plano:

**Windows (PowerShell):**
```powershell
Start-Process python -ArgumentList "monitor_live.py" -WindowStyle Hidden
```

**Linux/Mac:**
```bash
nohup python monitor_live.py &
```

---

## 📞 Soporte

Si tienes problemas:

1. Verifica que hayas enviado `/start` al bot
2. Ejecuta `python validate_telegram.py` para diagnóstico
3. Revisa que el archivo `.env` tenga las credenciales correctas
4. Asegúrate de tener internet para conectar a Binance y Telegram

---

## ⚠️ Notas Importantes

- ⏱️ **Timeframe 5m**: Las señales se generan cada 5 minutos
- 🔄 **Retraso normal**: Puede haber 1-2 minutos de retraso entre la vela y la alerta
- 📶 **Conexión**: Requiere internet estable
- 💾 **Recursos**: Consumo mínimo de CPU/RAM (~30MB)

---

¡Tu sistema NextWave AI con alertas de Telegram está listo! 🚀
