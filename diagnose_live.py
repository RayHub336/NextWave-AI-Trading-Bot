import requests
import ccxt
import os
from dotenv import load_dotenv

load_dotenv()

print("=== PASO 1: TEST TELEGRAM ===")
token = os.getenv("TELEGRAM_TOKEN")
chat_id = os.getenv("CHAT_ID")
print(f"Token encontrado: {'SI' if token else 'NO'}")
print(f"Chat ID encontrado: {'SI' if chat_id else 'NO'}")

try:
    r = requests.get(
        f"https://api.telegram.org/bot{token}/getMe",
        timeout=10
    )
    print(f"Telegram API HTTP status: {r.status_code}")
    data = r.json()
    if data.get("ok"):
        bot_name = data["result"]["username"]
        print(f"Bot activo: @{bot_name}")
    else:
        desc = data.get("description", "")
        print(f"ERROR Telegram API: {desc}")
        if "Unauthorized" in desc:
            print(">>> CAUSA DETECTADA: Token invalido o revocado (Unauthorized)")
except requests.exceptions.ConnectionError as e:
    print(f">>> CAUSA DETECTADA: Connection Refused - {e}")
except requests.exceptions.Timeout:
    print(">>> CAUSA DETECTADA: Timeout conectando a Telegram API")
except Exception as e:
    print(f"Error inesperado Telegram: {e}")

print()
print("=== PASO 2: TEST OKX CONNECTION ===")
try:
    exchange = ccxt.okx({"enableRateLimit": True})
    ticker = exchange.fetch_ticker("SOL/USDT")
    print(f"OKX OK - SOL/USDT precio actual: {ticker['last']}")
except ccxt.NetworkError as e:
    print(f">>> CAUSA DETECTADA: OKX Network Error / Connection Refused: {e}")
except ccxt.AuthenticationError as e:
    print(f">>> CAUSA DETECTADA: OKX Unauthorized / API Key error: {e}")
except ccxt.ExchangeError as e:
    print(f">>> CAUSA DETECTADA: OKX API Error: {e}")
except Exception as e:
    print(f"OKX Error inesperado: {type(e).__name__}: {e}")

print()
print("=== PASO 3: VERIFICACION PROCESOS BOT ===")
import subprocess
try:
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq python.exe", "/FO", "CSV"],
        capture_output=True, text=True, timeout=5
    )
    lines = result.stdout.strip().split("\n")
    python_procs = [l for l in lines if "python" in l.lower()]
    if python_procs:
        print(f"Procesos Python activos: {len(python_procs)}")
        for p in python_procs:
            print(f"  {p}")
    else:
        print("ALERTA: No hay procesos Python activos - EL BOT ESTA CAIDO")
except Exception as e:
    print(f"Error verificando procesos: {e}")
