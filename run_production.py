#!/usr/bin/env python3
"""
NextWave AI - Production Runner
Ejecuta el monitor en modo producción con auto-reinicio y manejo de errores robusto.
"""

import os
import sys
import time
import signal
import subprocess
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Flag para indicar shutdown limpio
shutdown_requested = False


def signal_handler(signum, frame):
    """Maneja señales de sistema para shutdown limpio."""
    global shutdown_requested
    print(f"\n⚠️  Señal {signum} recibida. Iniciando shutdown limpio...")
    shutdown_requested = True


def log_message(message, level="INFO"):
    """Registra mensajes con timestamp."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] [{level}] {message}")


def run_monitor():
    """
    Ejecuta el monitor con auto-reinicio en caso de errores.
    """
    global shutdown_requested
    
    # Registrar handlers de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    log_message("=" * 70)
    log_message("NEXTWAVE AI - PRODUCTION RUNNER INICIADO")
    log_message("=" * 70)
    
    # Configuración desde .env
    symbol = os.getenv('SYMBOL', 'SOL/USDT')
    timeframe = os.getenv('TIMEFRAME', '5m')
    
    log_message(f"Configuración: {symbol} @ {timeframe}")
    log_message("Modo: Auto-reinicio habilitado")
    log_message("Presiona Ctrl+C para detener")
    log_message("=" * 70)
    
    restart_count = 0
    max_consecutive_errors = 5
    consecutive_errors = 0
    
    while not shutdown_requested:
        try:
            log_message(f"Iniciando monitor... (reinicio #{restart_count})")
            
            # Importar módulo de monitoreo
            from monitor_live import monitor_signals
            
            # Ejecutar monitor
            monitor_signals(
                symbol=symbol,
                timeframe=timeframe,
                interval_seconds=60,
                send_alerts=True
            )
            
            # Si llegamos aquí, el monitor terminó normalmente
            log_message("Monitor terminado normalmente")
            consecutive_errors = 0
            
            if shutdown_requested:
                break
            
        except KeyboardInterrupt:
            log_message("Interrupción de teclado detectada", "WARNING")
            shutdown_requested = True
            break
            
        except ImportError as e:
            log_message(f"Error de importación: {e}", "CRITICAL")
            log_message("Verifica que todas las dependencias estén instaladas", "ERROR")
            log_message("Ejecuta: pip install -r requirements.txt", "ERROR")
            consecutive_errors += 1
            
        except Exception as e:
            consecutive_errors += 1
            log_message(f"Error inesperado ({consecutive_errors}/{max_consecutive_errors}): {e}", "ERROR")
            
            # Si hay muchos errores consecutivos, detener
            if consecutive_errors >= max_consecutive_errors:
                log_message(
                    f"Demasiados errores consecutivos ({max_consecutive_errors}). Deteniendo...",
                    "CRITICAL"
                )
                break
            
            # Esperar antes de reintentar
            wait_time = min(30 * consecutive_errors, 300)  # Max 5 minutos
            log_message(f"Reintentando en {wait_time} segundos...", "WARNING")
            
            for i in range(wait_time):
                if shutdown_requested:
                    break
                time.sleep(1)
        
        if not shutdown_requested:
            restart_count += 1
            log_message(f"Reiniciando monitor (intento #{restart_count})...")
            time.sleep(5)  # Pausa breve antes de reiniciar
    
    log_message("=" * 70)
    log_message("SHUTDOWN COMPLETADO")
    log_message(f"Total de reinicios: {restart_count}")
    log_message("=" * 70)


if __name__ == "__main__":
    try:
        run_monitor()
    except Exception as e:
        log_message(f"Error fatal en runner: {e}", "CRITICAL")
        sys.exit(1)
