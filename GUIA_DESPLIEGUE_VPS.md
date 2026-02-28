# 🚀 NextWave AI - Guía de Despliegue en VPS

## 📋 Archivos de Despliegue Creados

| Archivo | Propósito |
|---------|-----------|
| `deploy.sh` | Script de instalación automatizada |
| `run_production.py` | Runner con auto-reinicio |
| `nextwave.service` | Servicio systemd para el bot |
| `requirements.txt` | Dependencias actualizadas |

---

## 🎯 Despliegue Paso a Paso

### **1. Preparar VPS (Local → VPS)**

#### Opción A: Copiar archivos vía SCP
```bash
# Desde tu máquina local (Windows PowerShell o Git Bash)
scp -r c:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica root@TU_VPS_IP:/root/nextwave-ai
```

#### Opción B: Usar Git (Recomendado)
```bash
# En tu máquina local
cd c:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/tu-usuario/nextwave-ai.git
git push -u origin main

# En el VPS
ssh root@TU_VPS_IP
git clone https://github.com/tu-usuario/nextwave-ai.git ~/nextwave-ai
```

---

### **2. Ejecutar Script de Instalación**

```bash
# Conectar al VPS
ssh root@TU_VPS_IP

# Navegar al directorio
cd ~/nextwave-ai

# Dar permisos de ejecución
chmod +x deploy.sh

# Ejecutar instalación automatizada
./deploy.sh
```

El script automáticamente:
- ✅ Actualiza el sistema (apt update/upgrade)
- ✅ Instala Python 3, pip, venv, screen, git
- ✅ Crea entorno virtual
- ✅ Instala todas las dependencias

---

### **3. Configurar Variables de Entorno**

```bash
# Crear archivo .env
nano ~/nextwave-ai/.env
```

Agregar:
```env
TELEGRAM_TOKEN=8589170618:AAFsQfkuBGFXkr_dpFcXg-k3smfNL-yjRzs
CHAT_ID=6217573462
SYMBOL=SOL/USDT
TIMEFRAME=5m
LIMIT=500
```

Guardar: `Ctrl+O`, `Enter`, `Ctrl+X`

---

### **4. Validar Configuración**

```bash
cd ~/nextwave-ai
source venv/bin/activate
python validate_telegram.py
```

Deberías ver:
```
✅ TOKEN VÁLIDO
✅ CHAT ID VÁLIDO
✅ MENSAJE ENVIADO EXITOSAMENTE
```

---

### **5. Iniciar Bot en Producción**

#### **Opción A: Modo Screen (Persistente)**
```bash
# Crear sesión de screen
screen -S nextwave

# Activar entorno virtual
cd ~/nextwave-ai
source venv/bin/activate

# Ejecutar runner de producción
python run_production.py
```

**Controles de Screen:**
- `Ctrl+A` luego `D` → Salir de screen (bot sigue corriendo)
- `screen -r nextwave` → Volver a la sesión
- `screen -ls` → Listar sesiones activas

#### **Opción B: Modo Systemd (Recomendado - Auto-inicio)**
```bash
# Editar archivo de servicio con tu usuario
nano ~/nextwave-ai/nextwave.service
# Reemplaza YOUR_USERNAME con tu usuario real

# Copiar servicio a systemd
sudo cp ~/nextwave-ai/nextwave.service /etc/systemd/system/

# Recargar systemd
sudo systemctl daemon-reload

# Habilitar inicio automático
sudo systemctl enable nextwave.service

# Iniciar servicio
sudo systemctl start nextwave.service

# Ver estado
sudo systemctl status nextwave.service

# Ver logs en tiempo real
sudo journalctl -u nextwave.service -f
```

**Comandos Systemd:**
```bash
sudo systemctl start nextwave     # Iniciar
sudo systemctl stop nextwave      # Detener
sudo systemctl restart nextwave   # Reiniciar
sudo systemctl status nextwave    # Ver estado
journalctl -u nextwave -n 50      # Ver últimas 50 líneas de log
```

---

## 📊 Verificar que el Bot Esté Corriendo

### **Método 1: Ver procesos**
```bash
ps aux | grep python
htop  # Interfaz visual (presiona F3 y busca "python")
```

### **Método 2: Ver logs**
```bash
# Si usas screen:
screen -r nextwave

# Si usas systemd:
sudo journalctl -u nextwave.service -f
```

### **Método 3: Verificar en Telegram**
Deberías recibir el mensaje de inicio y alertas cuando haya señales.

---

## 🔄 Actualizar el Bot

```bash
# Si usas Git:
cd ~/nextwave-ai
git pull

# Si usas SCP, vuelve a copiar archivos

# Reiniciar el bot:
# Con screen: Ctrl+C en la sesión, luego python run_production.py
# Con systemd: sudo systemctl restart nextwave
```

---

## 🛠️ Solución de Problemas

### **Bot no envía alertas**
```bash
# Verificar que Telegram esté configurado:
cd ~/nextwave-ai
source venv/bin/activate
python validate_telegram.py
```

### **Error "ModuleNotFoundError"**
```bash
# Reinstalar dependencias:
cd ~/nextwave-ai
source venv/bin/activate
pip install -r requirements.txt
```

### **Bot se detiene solo**
```bash
# Ver logs de errores:
sudo journalctl -u nextwave.service -n 100

# O revisar logs del runner:
tail -f ~/nextwave-ai/bot.log  # Si redirigiste la salida
```

### **Memoria o CPU alta**
```bash
# Monitorear recursos:
htop

# Limitar memoria en systemd (editar nextwave.service):
# Descomentar: MemoryLimit=500M
```

---

## 📝 Archivos Importantes en el VPS

```
~/nextwave-ai/
├── venv/                    # Entorno virtual de Python
├── .env                     # Credenciales (¡PRIVADO!)
├── run_production.py        # Runner de producción
├── monitor_live.py          # Monitor en tiempo real
├── notifier.py             # Cliente de Telegram
├── indicators.py           # Cálculo de señales
├── data_loader.py          # Descarga de datos
├── requirements.txt        # Dependencias
└── logs/                   # Logs (si los guardas)
```

---

## 🔐 Seguridad

### **Proteger archivo .env**
```bash
chmod 600 ~/nextwave-ai/.env
```

### **Firewall (Opcional)**
```bash
# Permitir solo SSH y cerrar otros puertos
sudo ufw allow ssh
sudo ufw enable
```

### **Actualizar sistema regularmente**
```bash
sudo apt update && sudo apt upgrade -y
```

---

## 📈 Monitoreo Recomendado

### **Ver señales en tiempo real**
```bash
# Con screen:
screen -r nextwave

# Con systemd:
sudo journalctl -u nextwave.service -f
```

### **Verificar uso de recursos**
```bash
htop
# O
top
```

### **Revisar conexión a internet**
```bash
ping -c 4 binance.com
curl -I https://api.telegram.org
```

---

## 🚨 Comandos de Emergencia

### **Detener bot inmediatamente**
```bash
# Screen:
screen -r nextwave
# Presiona Ctrl+C

# Systemd:
sudo systemctl stop nextwave
```

### **Matar proceso a la fuerza**
```bash
pkill -f run_production.py
# O
killall python3
```

---

## ✅ Checklist Post-Despliegue

- [ ] VPS actualizado y dependencias instaladas
- [ ] Archivo `.env` configurado con credenciales correctas
- [ ] Telegram validado (`validate_telegram.py` exitoso)
- [ ] Bot corriendo (screen o systemd)
- [ ] Mensaje de inicio recibido en Telegram
- [ ] Logs monitoreados para confirmar funcionamiento
- [ ] Auto-reinicio configurado (systemd recomendado)

---

## 📞 Comandos de Referencia Rápida

```bash
# Conectar al VPS
ssh root@TU_VPS_IP

# Ver sesiones de screen
screen -ls

# Reconectar a sesión
screen -r nextwave

# Ver estado del servicio
sudo systemctl status nextwave

# Ver logs en vivo
sudo journalctl -u nextwave.service -f

# Reiniciar bot
sudo systemctl restart nextwave

# Actualizar código
cd ~/nextwave-ai && git pull && sudo systemctl restart nextwave
```

---

¡Tu bot está listo para operar 24/7 en el VPS! 🚀
