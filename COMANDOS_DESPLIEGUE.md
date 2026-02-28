# 🚀 Comandos de Despliegue - DigitalOcean (64.225.18.216)

## Paso 1: Subir Archivos al Servidor

Ejecuta este comando desde **PowerShell** en tu máquina Windows:

```powershell
scp -r "c:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica\*" root@64.225.18.216:/root/nextwave-ai/
```

> **Nota:** Te pedirá la contraseña de root de tu Droplet. Escríbela (no se verá mientras escribes).

---

## Paso 2: Conectar al Servidor

```powershell
ssh root@64.225.18.216
```

---

## Paso 3: Ejecutar Instalación Automatizada

Una vez dentro del servidor:

```bash
cd /root/nextwave-ai
chmod +x deploy.sh
./deploy.sh
```

El script instalará automáticamente:
- ✅ Python 3, pip, venv
- ✅ Screen, git, htop
- ✅ Todas las dependencias (ccxt, pandas, requests, etc.)

---

## Paso 4: Verificar Configuración de Telegram

```bash
cd /root/nextwave-ai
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

## Paso 5: Iniciar Bot en Producción

### **Opción A: Con Screen (Recomendado para empezar)**

```bash
screen -S nextwave
cd /root/nextwave-ai
source venv/bin/activate
python run_production.py
```

**Para salir sin detener el bot:**
1. Presiona `Ctrl+A`
2. Luego presiona `D`

**Para volver a ver el bot:**
```bash
screen -r nextwave
```

---

### **Opción B: Con Systemd (Para auto-inicio)**

```bash
# Editar archivo de servicio (cambiar YOUR_USERNAME por root)
nano /root/nextwave-ai/nextwave.service

# Modificar estas líneas:
# User=root
# WorkingDirectory=/root/nextwave-ai
# Environment="PATH=/root/nextwave-ai/venv/bin"
# ExecStart=/root/nextwave-ai/venv/bin/python run_production.py

# Guardar: Ctrl+O, Enter, Ctrl+X

# Copiar e instalar servicio
sudo cp /root/nextwave-ai/nextwave.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable nextwave
sudo systemctl start nextwave

# Ver estado
sudo systemctl status nextwave

# Ver logs en tiempo real
sudo journalctl -u nextwave -f
```

---

## 🔍 Comandos de Monitoreo

### **Ver si el bot está corriendo**
```bash
ps aux | grep python
```

### **Ver logs del bot (si usas screen)**
```bash
screen -r nextwave
```

### **Ver logs del bot (si usas systemd)**
```bash
sudo journalctl -u nextwave -f
```

### **Monitorear recursos del servidor**
```bash
htop
```

---

## 🛑 Comandos de Control

### **Detener bot (screen)**
```bash
screen -r nextwave
# Dentro de la sesión: Ctrl+C
```

### **Detener bot (systemd)**
```bash
sudo systemctl stop nextwave
```

### **Reiniciar bot (systemd)**
```bash
sudo systemctl restart nextwave
```

---

## ✅ Checklist de Despliegue

- [ ] Archivos subidos al servidor (Paso 1)
- [ ] Instalación ejecutada correctamente (Paso 3)
- [ ] Telegram validado exitosamente (Paso 4)
- [ ] Bot iniciado y corriendo (Paso 5)
- [ ] Mensaje de inicio recibido en Telegram
- [ ] Check de estado: bot descargando velas

---

## 🆘 Solución de Problemas

### **Error: Permission denied (publickey)**
Tu servidor requiere autenticación por clave SSH. Usa:
```powershell
# Generar clave SSH (si no tienes)
ssh-keygen -t rsa -b 4096

# Copiar clave al servidor
type $env:USERPROFILE\.ssh\id_rsa.pub | ssh root@64.225.18.216 "cat >> ~/.ssh/authorized_keys"
```

### **Error: Connection refused**
Verifica que el servidor esté encendido en el panel de DigitalOcean.

### **Bot no envía alertas**
```bash
# Verificar Telegram
cd /root/nextwave-ai
source venv/bin/activate
python validate_telegram.py

# Verificar que hayas enviado /start a @MiNextWave_bot
```

---

## 📞 Comandos de Referencia Rápida

```bash
# Conectar
ssh root@64.225.18.216

# Ver bot
screen -r nextwave

# Ver logs
sudo journalctl -u nextwave -f

# Reiniciar bot
sudo systemctl restart nextwave

# Actualizar código
cd /root/nextwave-ai && git pull && sudo systemctl restart nextwave
```

---

¡Listo! Tu bot estará corriendo 24/7 monitoreando SOL/USDT 🚀
