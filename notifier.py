"""
NextWave AI Replica - Telegram Notifier
Envía alertas de señales de trading vía Telegram Bot.

Usa las credenciales del archivo .env:
- TELEGRAM_TOKEN: Token del bot de Telegram
- CHAT_ID: ID del chat donde se enviarán las alertas
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class TelegramNotifier:
    """Cliente para enviar notificaciones vía Telegram Bot API."""
    
    def __init__(self, token=None, chat_id=None):
        """
        Inicializa el notificador de Telegram.
        
        Args:
            token: Token del bot (opcional, se lee desde .env si no se proporciona)
            chat_id: ID del chat (opcional, se lee desde .env si no se proporciona)
        """
        self.token = token or os.getenv('TELEGRAM_TOKEN')
        self.chat_id = chat_id or os.getenv('CHAT_ID')
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        
        if not self.token or not self.chat_id:
            raise ValueError(
                "❌ Falta TELEGRAM_TOKEN o CHAT_ID en el archivo .env"
            )
    
    def send_message(self, text, parse_mode='Markdown'):
        """
        Envía un mensaje de texto al chat configurado.
        
        Args:
            text: Texto del mensaje
            parse_mode: Formato del mensaje ('Markdown' o 'HTML')
            
        Returns:
            True si el envío fue exitoso, False en caso contrario
        """
        url = f"{self.base_url}/sendMessage"
        payload = {
            'chat_id': self.chat_id,
            'text': text,
            'parse_mode': parse_mode
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error al enviar mensaje de Telegram: {e}")
            return False
    
    def send_signal_alert(self, signal_type, symbol, price, timestamp=None):
        """
        Envía una alerta formateada de señal de trading.
        
        Args:
            signal_type: 'LONG' o 'SHORT'
            symbol: Par de trading (ej: 'SOL/USDT')
            price: Precio actual
            timestamp: Timestamp de la señal (opcional)
        """
        # Emoji según tipo de señal
        emoji = "🟢" if signal_type.upper() == "LONG" else "🔴"
        
        # Formatear timestamp
        if timestamp is None:
            timestamp = datetime.now()
        elif isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            except:
                pass
        
        time_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')
        
        # Construir mensaje
        message = f"""
🚨 *NUEVA SEÑAL - NextWave AI* 🚨

{emoji} *{signal_type.upper()}* {emoji}

📊 *Par:* {symbol}
💰 *Precio:* ${price:.4f}
🕒 *Hora:* {time_str}

⚡ Configuración: HMA(20, HL2, 0.78, -3)
📈 Timeframe: 5m
        """.strip()
        
        return self.send_message(message)

    def send_signal_alert_ml(
        self,
        signal_type: str,
        symbol: str,
        price: float,
        timestamp,
        ai_label: str,
        prob_pct: float,
        approved: bool,
        features: dict = None,
    ) -> bool:
        """
        Envía alerta de señal enriquecida con decisión del filtro ML.

        Args:
            signal_type : 'LONG' o 'SHORT'
            symbol      : Par de trading
            price       : Precio de cierre de la vela
            timestamp   : datetime del momento de la señal
            ai_label    : Texto de decisión (APROBADA / DESCARTADA / sin datos)
            prob_pct    : Porcentaje de confianza de la clase 1 (0-100)
            approved    : True si prob >= umbral
            features    : Dict con las features calculadas (puede ser None)
        """
        emoji = "🟢" if signal_type.upper() == "LONG" else "🔴"

        if isinstance(timestamp, str):
            try:
                from datetime import datetime as dt
                timestamp = dt.fromisoformat(timestamp.replace('Z', '+00:00'))
            except Exception:
                pass
        time_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')

        # ── Bloque de decisión IA ──────────────────────────────────────────────
        if prob_pct > 0:
            bar_filled  = int(prob_pct / 10)           # 0-10 bloques
            bar_empty   = 10 - bar_filled
            prob_bar    = "█" * bar_filled + "░" * bar_empty
            ai_block    = (
                f"\n🤖 *Filtro de Inteligencia Artificial*\n"
                f"{'─' * 30}\n"
                f"Decisión : *{ai_label}*\n"
                f"Confianza: `{prob_bar}` {prob_pct:.1f}%\n"
            )
        else:
            ai_block = f"\n🤖 *Filtro ML*: {ai_label}\n"

        # ── Bloque de features ─────────────────────────────────────────────────
        feat_block = ""
        if features:
            feat_block = (
                f"\n📐 *Features de la señal*\n"
                f"{'─' * 30}\n"
                f"RSI-14    : `{features.get('rsi_14', 0):.1f}`\n"
                f"ATR-14    : `{features.get('atr_14', 0):.4f}`\n"
                f"Vol Rel   : `{features.get('vol_relativo', 0):.2f}x`\n"
                f"Ret 1v    : `{features.get('returns_1', 0)*100:.3f}%`\n"
                f"Spread HL : `{features.get('spread_hl_pct', 0)*100:.3f}%`\n"
            )

        # ── Mensaje completo ───────────────────────────────────────────────────
        decision_emoji = "✅" if approved else "❌"
        message = (
            f"🚨 *NUEVA SEÑAL — NextWave AI* 🚨\n\n"
            f"{emoji} *{signal_type.upper()}* {emoji}\n\n"
            f"📊 *Par:*   {symbol}\n"
            f"💰 *Precio:* `${price:.4f}`\n"
            f"🕒 *Hora:*  {time_str}\n"
            f"⚡ Config: HMA(31, HLC3, 0.89, \\-1)"
            f"{ai_block}"
            f"{feat_block}\n"
            f"{decision_emoji} *{ai_label}*"
        )

        return self.send_message(message)

    def send_summary(self, symbol, total_candles, total_signals, long_count, short_count):
        """
        Envía un resumen del análisis de señales.
        
        Args:
            symbol: Par de trading
            total_candles: Total de velas analizadas
            total_signals: Total de señales generadas
            long_count: Cantidad de señales LONG
            short_count: Cantidad de señales SHORT
        """
        message = f"""
📊 *RESUMEN DE ANÁLISIS* 📊

*Par:* {symbol}
*Velas analizadas:* {total_candles}

🟢 *Señales LONG:* {long_count}
🔴 *Señales SHORT:* {short_count}
📈 *Total:* {total_signals}

✅ Análisis completado con éxito
        """.strip()
        
        return self.send_message(message)
    
    def send_error(self, error_message):
        """
        Envía una notificación de error.
        
        Args:
            error_message: Descripción del error
        """
        message = f"""
⚠️ *ERROR - NextWave AI* ⚠️

{error_message}

Por favor, verifica la configuración.
        """.strip()
        
        return self.send_message(message)
    
    def test_connection(self):
        """
        Prueba la conexión con Telegram enviando un mensaje de prueba.
        
        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        print("🔄 Probando conexión con Telegram...")
        
        test_message = """
✅ *Conexión exitosa con Telegram*

El bot NextWave AI está configurado correctamente y listo para enviar alertas.

🚀 Sistema operativo
        """.strip()
        
        success = self.send_message(test_message)
        
        if success:
            print("✅ Mensaje de prueba enviado correctamente")
        else:
            print("❌ Error al enviar mensaje de prueba")
        
        return success


def main():
    """Función de prueba del notificador."""
    
    print("=" * 60)
    print("   NEXTWAVE AI - PRUEBA DE TELEGRAM NOTIFIER")
    print("=" * 60)
    print()
    
    try:
        # Crear instancia del notificador
        notifier = TelegramNotifier()
        
        # Obtener símbolo desde .env
        symbol = os.getenv('SYMBOL', 'SOL/USDT')
        
        # Probar conexión
        if not notifier.test_connection():
            print("\n❌ No se pudo establecer conexión con Telegram")
            print("Verifica tu TELEGRAM_TOKEN y CHAT_ID en el archivo .env")
            return
        
        # Enviar señal de prueba LONG
        print(f"\n🔄 Enviando señal de prueba LONG para {symbol}...")
        notifier.send_signal_alert(
            signal_type='LONG',
            symbol=symbol,
            price=123.45,
            timestamp=datetime.now()
        )
        
        # Enviar señal de prueba SHORT
        print(f"🔄 Enviando señal de prueba SHORT para {symbol}...")
        notifier.send_signal_alert(
            signal_type='SHORT',
            symbol=symbol,
            price=123.20,
            timestamp=datetime.now()
        )
        
        # Enviar resumen de prueba
        print("🔄 Enviando resumen de prueba...")
        notifier.send_summary(
            symbol=symbol,
            total_candles=500,
            total_signals=15,
            long_count=8,
            short_count=7
        )
        
        print("\n" + "=" * 60)
        print("✅ ¡Prueba completada! Revisa tu Telegram.")
        print("=" * 60)
        
    except ValueError as e:
        print(f"\n{e}")
        print("\nAsegúrate de tener un archivo .env con:")
        print("  TELEGRAM_TOKEN=tu_token_aqui")
        print("  CHAT_ID=tu_chat_id_aqui")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")


if __name__ == "__main__":
    main()
