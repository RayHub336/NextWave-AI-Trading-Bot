"""
Utilidad para validar la configuración de Telegram Bot.

Este script verifica si el token de Telegram es válido usando la API de getMe.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()


def validate_telegram_token(token):
    """Valida un token de Telegram Bot usando getMe."""
    url = f"https://api.telegram.org/bot{token}/getMe"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get('ok'):
            bot_info = data.get('result', {})
            print("\n✅ TOKEN VÁLIDO")
            print(f"   Bot Name: {bot_info.get('first_name', 'N/A')}")
            print(f"   Username: @{bot_info.get('username', 'N/A')}")
            print(f"   Bot ID: {bot_info.get('id', 'N/A')}")
            return True
        else:
            print(f"\n❌ TOKEN INVÁLIDO: {data.get('description', 'Error desconocido')}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error de conexión: {e}")
        return False


def get_chat_id_info(token, chat_id):
    """Obtiene información sobre un chat ID."""
    url = f"https://api.telegram.org/bot{token}/getChat"
    
    try:
        response = requests.get(url, params={'chat_id': chat_id}, timeout=10)
        data = response.json()
        
        if data.get('ok'):
            chat_info = data.get('result', {})
            print("\n✅ CHAT ID VÁLIDO")
            print(f"   Type: {chat_info.get('type', 'N/A')}")
            if chat_info.get('first_name'):
                print(f"   Name: {chat_info.get('first_name', '')} {chat_info.get('last_name', '')}")
            if chat_info.get('username'):
                print(f"   Username: @{chat_info.get('username', 'N/A')}")
            return True
        else:
            print(f"\n⚠️  No se pudo verificar el CHAT_ID: {data.get('description', 'Error desconocido')}")
            print("   Nota: Es normal si el bot no ha iniciado conversación con este usuario aún.")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False


def main():
    """Función principal."""
    print("=" * 70)
    print("   VALIDADOR DE CONFIGURACIÓN DE TELEGRAM BOT")
    print("=" * 70)
    
    # Leer credenciales desde .env
    token = os.getenv('TELEGRAM_TOKEN')
    chat_id = os.getenv('CHAT_ID')
    
    if not token:
        print("\n❌ TELEGRAM_TOKEN no encontrado en .env")
        return
    
    if not chat_id:
        print("\n❌ CHAT_ID no encontrado en .env")
        return
    
    print(f"\n📋 Configuración detectada:")
    print(f"   Token: {token[:10]}...{token[-5:] if len(token) > 15 else ''}")
    print(f"   Chat ID: {chat_id}")
    
    # Validar token
    print("\n" + "=" * 70)
    print("1. Validando TELEGRAM_TOKEN...")
    print("=" * 70)
    
    token_valid = validate_telegram_token(token)
    
    if not token_valid:
        print("\n⚠️  Por favor, verifica tu TELEGRAM_TOKEN en el archivo .env")
        print("\nPara obtener un token válido:")
        print("   1. Habla con @BotFather en Telegram")
        print("   2. Usa el comando /newbot")
        print("   3. Sigue las instrucciones para crear tu bot")
        print("   4. Copia el token que te proporciona")
        return
    
    # Validar chat ID
    print("\n" + "=" * 70)
    print("2. Validando CHAT_ID...")
    print("=" * 70)
    
    get_chat_id_info(token, chat_id)
    
    print("\n" + "=" * 70)
    print("3. Enviando mensaje de prueba...")
    print("=" * 70)
    
    # Intentar enviar mensaje
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': '✅ *Configuración exitosa!*\n\nTu bot NextWave AI está correctamente configurado.',
        'parse_mode': 'Markdown'
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        data = response.json()
        
        if data.get('ok'):
            print("\n✅ MENSAJE ENVIADO EXITOSAMENTE")
            print("   Revisa tu Telegram para confirmar.")
        else:
            print(f"\n❌ Error al enviar: {data.get('description', 'Error desconocido')}")
            
            if 'chat not found' in data.get('description', '').lower():
                print("\n⚠️  El bot no puede enviar mensajes a este chat aún.")
                print("   SOLUCIÓN: Abre Telegram y envía cualquier mensaje a tu bot.")
                print("   Luego ejecuta este script nuevamente.")
                
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n" + "=" * 70)
    print("✅ Validación completada")
    print("=" * 70)


if __name__ == "__main__":
    main()
